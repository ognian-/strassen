"""Plan-7 live completion state for orbit-first U3 work units.

This module connects the compiled goal buckets to one active-domain service.
The service owns clean saturation, junk parity units, conservative closure,
the residual-span witness, partial sign projection, and the local-energy
ordering score.  Search scheduling and the deterministic fringe decoder are
kept as thin clients of this state transition layer.

The first production stratum has four committed two-goal seeds and nineteen
one-goal domains.  The representation also keeps a canonical zero-goal pool
so later clean ``z > 0`` strata use the same correctness path.
"""

from __future__ import annotations

from dataclasses import dataclass, field, replace
from functools import lru_cache
import hashlib
import json
from time import perf_counter_ns
from typing import Iterable, Mapping, Sequence

from gadget_universe import pop
from plan7_records import target_action_digest as canonical_target_action_digest
from u3_branch import (
    BranchSpec,
    branch_compiler_digest,
    goal_incidence_index,
    search_dictionary_digest,
    stable_digest,
)
from u3_compiler import ColumnRecord, compile_columns, compiler_summary, raw_dictionary
from u3_partial_sign import (
    ProjectedSignState,
    build_projected_sign_state,
    local_energy_lower_bound,
    rebuild_and_verify_partial_dependency,
    term_from_column_record,
)
from u3_symmetry import (
    apply_word,
    canonical_seed_matching,
    seed_matching_orbit,
    seed_matching_stabilizer,
    symmetry_group,
    word_stabilizer,
)


LIVE_SCHEMA_VERSION = 1
ORDERING_POLICIES = (
    "dictionary-index",
    "port-conflict-first",
    "smallest-domain-first",
    "maximum-closure-first",
    "maximum-rank-drop-first",
    "maximum-sign-row-first",
    "hybrid-v1",
)
LIVE_STRUCTURAL_RULES = (
    "clean-multiplicity-overflow",
    "typed-domain-quota-failure",
    "junk-unit-domain-empty",
    "junk-unit-force",
    "closure",
    "odd-111-unreachable",
    "typed-junk-capacity",
    "closed-unpinned-component-observed",
    "residual-outside-active-span",
    "partial-sign-charged-dependency",
)


class U3LiveError(ValueError):
    """A live work unit, transition, or proof record is malformed."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise U3LiveError(message)


def _canonical_indices(values: Iterable[int]) -> tuple[int, ...]:
    try:
        output = tuple(values)
    except TypeError as exc:
        raise U3LiveError("candidate domain must be a bounded iterable") from exc
    _require(output == tuple(sorted(set(output)))
             and all(type(value) is int and 0 <= value < 91_125
                     for value in output),
             "candidate indices must be sorted, distinct, and in the U3 chart")
    return output


def _digest_indices(kind: str, values: Sequence[int]) -> str:
    return stable_digest({"kind": kind, "indices": list(values)})


@lru_cache(maxsize=1)
def live_ordering_service_contract() -> tuple[tuple[str, str], ...]:
    """Canonical semantics whose drift invalidates live DFS cursors."""

    return tuple(sorted({
        "dictionary-index": (
            "least_remaining_goal_then_dictionary_index;_zero_goal_"
            "combination_after_goal_coverage"
        ),
        "port-conflict-first": (
            "candidate_score=(ports+odd_conflicts,ports,odd_conflicts)"
        ),
        "smallest-domain-first": (
            "minimum_(domain_size,one_before_zero,goal_coordinate);_candidate_"
            "dictionary_index"
        ),
        "maximum-closure-first": (
            "candidate_score=(accepted,new_closed+forced,forced,new_closed,_"
            "odd_conflicts)_after_exact_mandatory_fixed_point"
        ),
        "maximum-rank-drop-first": (
            "candidate_score=(accepted,active_expansion_span_rank_drop)_after_"
            "exact_mandatory_fixed_point"
        ),
        "maximum-sign-row-first": (
            "candidate_score=(accepted,exact_original_sign_rows_activated,_"
            "new_closed+forced,forced,new_closed)_after_exact_mandatory_fixed_"
            "point"
        ),
        "hybrid-v1": (
            "candidate_score=(accepted,new_closed+forced,odd_conflicts,ports,_"
            "exact_original_sign_rows_activated,forced,new_closed)"
        ),
        "domain_tie_break": (
            "maximize_(best_candidate_score,-domain_size,one_before_zero,_"
            "negative_goal_coordinate)"
        ),
        "candidate_tie_break": "canonical_dictionary_index",
        "preview_telemetry": "excluded_from_executed_rule_metrics",
        "rejected_preview_policy": (
            "sort_after_successors_without_fabricated_successor_metrics"
        ),
        "started_zero_combination_symmetry_quotient": "disabled",
    }.items()))


@lru_cache(maxsize=1)
def live_runtime_artifact_bindings() -> tuple[tuple[str, str], ...]:
    """Bind cursors to every implementation contract needed for exact replay."""

    from u3_completion import HASH_DECODER_SCHEMA_VERSION
    from u3_moves import EMBEDDED_CATALOG_SHA256
    from u3_partial_sign import PARTIAL_SIGN_SCHEMA_VERSION

    bindings = {
        "dictionary_sha256": search_dictionary_digest(),
        "branch_compiler_sha256": branch_compiler_digest(),
        "column_compiler_sha256": stable_digest(compiler_summary(include_rank=False)),
        "target_action_sha256": canonical_target_action_digest(),
        "ordering_service_sha256": stable_digest(
            dict(live_ordering_service_contract())
        ),
        "active_domain_service_sha256": stable_digest({
            "kind": "u3_live_active_domain_service",
            "schema_version": LIVE_SCHEMA_VERSION,
            "reconstruction": (
                "invert_each_bound_typed_candidate_domain_through_compiled_"
                "column_box_cells"
            ),
            "selected_columns_removed": True,
            "clean_saturated_cell_candidates_removed": True,
            "full_domain_reconstruction_is_target_action_equivariant": True,
            "started_zero_combination_symmetry_quotient": "disabled",
        }),
        "closure_service_sha256": stable_digest({
            "kind": "u3_live_conservative_closure_service",
            "schema_version": LIVE_SCHEMA_VERSION,
            "rule": "cell_is_closed_iff_no_reconstructible_active_candidate_touches_it",
            "multiplicity_alone_is_not_closure": True,
        }),
        "partial_sign_sha256": stable_digest({
            "kind": "u3_exact_partial_sign_projection",
            "schema_version": PARTIAL_SIGN_SCHEMA_VERSION,
            "complete_rectangle_rows": True,
            "exact_existential_projection": True,
            "dependency_rebuild_required": True,
        }),
        "decoder_sha256": stable_digest({
            "kind": "u3_typed_hash_fringe_decoder",
            "schema_version": HASH_DECODER_SCHEMA_VERSION,
            "mandatory_threshold": 2,
            "atomic_shards_and_resumable_cursors": True,
        }),
        "move_catalog_sha256": EMBEDDED_CATALOG_SHA256,
    }
    return tuple(sorted(bindings.items()))


@lru_cache(maxsize=1)
def live_runtime_artifact_digest() -> str:
    return stable_digest({
        "kind": "u3_plan7_live_runtime_artifact_bindings",
        "bindings": dict(live_runtime_artifact_bindings()),
    })


@dataclass(frozen=True, slots=True)
class TypedCandidateDomain:
    """Exactly one remaining one-goal decision slot."""

    goal_cell: int
    candidates: tuple[int, ...]

    def __post_init__(self) -> None:
        _require(type(self.goal_cell) is int and 0 <= self.goal_cell < 729,
                 "typed domain goal cell is outside the tensor space")
        _canonical_indices(self.candidates)

    @property
    def digest(self) -> str:
        return stable_digest({
            "kind": "u3_one_goal_typed_domain",
            "goal_cell": self.goal_cell,
            "candidates": list(self.candidates),
        })

    def to_data(self, *, include_candidates: bool = False) -> dict[str, object]:
        data: dict[str, object] = {
            "bucket": "one-goal",
            "goal_cell": self.goal_cell,
            "candidate_count": len(self.candidates),
            "domain_sha256": self.digest,
        }
        if include_candidates:
            data["candidates"] = list(self.candidates)
        return data


@dataclass(frozen=True, slots=True)
class LiveWorkUnit:
    """One matching/seed-tuple orbit completion root."""

    branch: BranchSpec
    matching: tuple[tuple[int, int], ...]
    matching_canonical_key: tuple[tuple[int, int], ...]
    matching_orbit_size: int
    matching_stabilizer_order: int
    seed_indices: tuple[int, ...]
    seed_tuple_canonical_key: tuple[int, ...]
    seed_tuple_stabilizer_order: int
    one_goal_domains: tuple[TypedCandidateDomain, ...]
    zero_goal_candidates: tuple[int, ...]
    full_compiled_domains: bool
    canonical_orbit_root: bool
    action_digest: str
    source_key: str
    schema_version: int = LIVE_SCHEMA_VERSION
    _work_unit_key: str = field(init=False, repr=False)

    def __post_init__(self) -> None:
        _require(self.schema_version == LIVE_SCHEMA_VERSION,
                 "live work-unit schema version changed")
        _require(type(self.branch) is BranchSpec and self.branch.q_goal == 0,
                 "live work unit requires a q_goal=0 branch")
        _require(self.matching == tuple(sorted(self.matching))
                 and all(type(pair) is tuple and len(pair) == 2
                         and pair[0] < pair[1] for pair in self.matching),
                 "live matching is malformed")
        endpoints = tuple(cell for pair in self.matching for cell in pair)
        _require(len(set(endpoints)) == len(endpoints)
                 and len(self.matching) == self.branch.s,
                 "live matching must contain the branch's disjoint seed pairs")
        _canonical_indices(self.seed_indices)
        _require(len(self.seed_indices) == self.branch.s,
                 "live seed tuple length differs from the two-goal quota")
        _require(self.one_goal_domains
                 == tuple(sorted(self.one_goal_domains,
                                 key=lambda domain: domain.goal_cell))
                 and len(self.one_goal_domains) == self.branch.u,
                 "live one-goal domains differ from the branch quota")
        _canonical_indices(self.zero_goal_candidates)
        _require(type(self.full_compiled_domains) is bool
                 and type(self.canonical_orbit_root) is bool,
                 "live work-unit scope flags must be booleans")
        _require(type(self.source_key) is str and self.source_key,
                 "live work-unit source key must be nonempty")
        _require(type(self.action_digest) is str and len(self.action_digest) == 64,
                 "live work-unit action digest is malformed")
        object.__setattr__(self, "_work_unit_key", stable_digest(
            self.to_data(include_domains=True, include_key=False)
        ))

    @property
    def work_unit_key(self) -> str:
        return self._work_unit_key

    @property
    def raw_completion_count_upper_bound(self) -> int:
        output = 1
        for domain in self.one_goal_domains:
            output *= len(domain.candidates)
        if self.branch.z:
            from math import comb

            output *= comb(len(self.zero_goal_candidates), self.branch.z)
        return output

    def to_data(
        self, *, include_domains: bool = False, include_key: bool = True
    ) -> dict[str, object]:
        data: dict[str, object] = {
            "schema_version": self.schema_version,
            "kind": "u3_orbit_first_live_work_unit",
            "branch": self.branch.to_data(),
            "matching": [list(pair) for pair in self.matching],
            "matching_canonical_key": [list(pair)
                                       for pair in self.matching_canonical_key],
            "matching_orbit_size": self.matching_orbit_size,
            "matching_stabilizer_order": self.matching_stabilizer_order,
            "seed_indices": list(self.seed_indices),
            "seed_tuple_canonical_key": list(self.seed_tuple_canonical_key),
            "seed_tuple_stabilizer_order": self.seed_tuple_stabilizer_order,
            "one_goal_domains": [
                domain.to_data(include_candidates=include_domains)
                for domain in self.one_goal_domains
            ],
            "zero_goal_candidate_count": len(self.zero_goal_candidates),
            "zero_goal_domain_sha256": _digest_indices(
                "u3_zero_goal_domain", self.zero_goal_candidates
            ),
            "full_compiled_domains": self.full_compiled_domains,
            "canonical_orbit_root": self.canonical_orbit_root,
            "action_sha256": self.action_digest,
            "source_key": self.source_key,
            "raw_completion_count_upper_bound": self.raw_completion_count_upper_bound,
        }
        if include_domains:
            data["zero_goal_candidates"] = list(self.zero_goal_candidates)
        if include_key:
            data["work_unit_key"] = self.work_unit_key
        return data


def _action_digest() -> str:
    # Plan-7 proof envelopes use one canonical encoding of the verified action
    # across the baseline, quotient, live-search, and result layers.
    return canonical_target_action_digest()


def build_live_work_unit(
    branch: BranchSpec,
    seed_indices: Iterable[int],
    *,
    one_goal_overrides: Mapping[int, Iterable[int]] | None = None,
    zero_goal_override: Iterable[int] | None = None,
    certify_complete_overrides: bool = False,
    require_canonical_root: bool = True,
    source_key: str = "plan7-orbit-first",
) -> LiveWorkUnit:
    """Compile one post-seed work unit and verify all typed domains."""

    _require(type(branch) is BranchSpec and branch.q_goal == 0,
             "work-unit builder requires a q_goal=0 BranchSpec")
    seeds = _canonical_indices(seed_indices)
    records = compile_columns()
    _require(len(seeds) == branch.s
             and all(records[index].goal_bucket == 2 for index in seeds),
             "seed tuple must contain exactly the branch's two-goal columns")
    matching = tuple(sorted(records[index].goal_pins for index in seeds))
    endpoints = tuple(cell for pair in matching for cell in pair)
    _require(len(set(endpoints)) == len(endpoints),
             "seed tuple repeats a goal pin")
    canonical_matching = canonical_seed_matching(matching)
    orbit = seed_matching_orbit(matching)
    matching_stabilizer = seed_matching_stabilizer(matching)
    tuple_images = tuple(sorted({apply_word(element, seeds)
                                 for element in matching_stabilizer}))
    tuple_key = tuple_images[0]
    tuple_stabilizer = tuple(element for element in matching_stabilizer
                             if apply_word(element, seeds) == seeds)
    canonical_root = matching == canonical_matching and seeds == tuple_key
    if require_canonical_root:
        _require(canonical_root,
                 "production work unit must use a canonical matching and seed tuple")

    incidence = goal_incidence_index()
    endpoint_set = set(endpoints)
    remaining_goals = tuple(cell for cell in incidence.goal_coordinates
                            if cell not in endpoint_set)
    _require(len(remaining_goals) == branch.u,
             "seed matching leaves the wrong number of one-goal pins")
    ordinal = {cell: index for index, cell in enumerate(incidence.goal_coordinates)}
    overrides = None if one_goal_overrides is None else {
        cell: _canonical_indices(values) for cell, values in one_goal_overrides.items()
    }
    if overrides is not None:
        _require(set(overrides) == set(remaining_goals),
                 "one-goal overrides must name every and only uncovered goal")
    if certify_complete_overrides:
        _require(overrides is not None,
                 "complete override certification requires explicit domains")
        seed_junk_counts: dict[int, int] = {}
        for index in seeds:
            for cell in records[index].junk_cells:
                seed_junk_counts[cell] = seed_junk_counts.get(cell, 0) + 1
        saturated_seed_junk = {
            cell for cell, count in seed_junk_counts.items() if count == 2
        }
        for cell in remaining_goals:
            expected = tuple(
                candidate for candidate in incidence.one_goal[ordinal[cell]]
                if not saturated_seed_junk.intersection(
                    records[candidate].junk_cells
                )
            )
            _require(overrides[cell] == expected,
                     "a certified full override omits or adds a seed-legal column")
    domains = []
    for cell in remaining_goals:
        candidates = (
            tuple(incidence.one_goal[ordinal[cell]])
            if overrides is None else overrides[cell]
        )
        _require(candidates and all(
            records[index].goal_bucket == 1
            and records[index].goal_pins == (cell,)
            for index in candidates
        ), "typed one-goal domain contains an incorrectly pinned column")
        domains.append(TypedCandidateDomain(cell, candidates))
    zero_candidates = (() if branch.z == 0 else (
        tuple(incidence.zero_goal)
        if zero_goal_override is None else _canonical_indices(zero_goal_override)
    ))
    _require(all(records[index].goal_bucket == 0 for index in zero_candidates),
             "zero-goal domain contains a pinned column")
    if branch.z:
        _require(len(zero_candidates) >= branch.z,
                 "zero-goal domain is smaller than the branch quota")

    full_domains = (
        (one_goal_overrides is None and zero_goal_override is None)
        or (certify_complete_overrides and branch.z == 0
            and zero_goal_override is None)
    )
    return LiveWorkUnit(
        branch,
        matching,
        canonical_matching,
        len(orbit),
        len(matching_stabilizer),
        seeds,
        tuple_key,
        len(tuple_stabilizer),
        tuple(domains),
        zero_candidates,
        full_domains,
        canonical_root,
        _action_digest(),
        source_key,
    )


def live_work_unit_from_seed_tuple_record(
    record: object,
    *,
    mode: str = "clean-signable",
) -> LiveWorkUnit:
    """Connect one exhausted Phase-1 tuple record to the live Phase-3 kernel."""

    try:
        seed_indices = tuple(record.seed_indices)
        domains = {
            int(domain.goal_cell): tuple(domain.candidate_indices)
            for domain in record.one_goal_domains
        }
        expected_matching_orbit_size = int(record.matching_orbit_size)
        expected_tuple_orbit_size = int(record.tuple_orbit_size)
        expected_tuple_stabilizer_order = int(record.tuple_stabilizer_order)
        expected_active_digest = str(record.active_domain_sha256)
        expected_phase1_matching_key = tuple(
            tuple(int(vertex) for vertex in pair)
            for pair in record.matching_key
        )
        action_sha = str(record.action_sha256)
        root_status = str(record.root_status)
    except (AttributeError, TypeError, ValueError) as exc:
        raise U3LiveError("object is not a Phase-1 seed tuple record") from exc
    _require(root_status == "active",
             "a Phase-1 root contradiction cannot become a live work unit")
    work_unit = build_live_work_unit(
        BranchSpec(23, 0, 19, 4, 0, mode),
        seed_indices,
        one_goal_overrides=domains,
        zero_goal_override=None,
        certify_complete_overrides=True,
        # Phase 1 freezes a hierarchical endpoint-then-pairing order, whereas
        # the older symmetry helper uses plain lexicographic pair order.  The
        # Phase-1 convention is replayed explicitly below.
        require_canonical_root=False,
        source_key="phase1-exhausted-matching-and-seed-tuple-orbit",
    )
    _require(work_unit.matching_orbit_size == expected_matching_orbit_size
             and (work_unit.matching_stabilizer_order
                  // work_unit.seed_tuple_stabilizer_order)
             == expected_tuple_orbit_size
             and work_unit.seed_tuple_stabilizer_order
             == expected_tuple_stabilizer_order,
             "Phase-1 and live orbit/stabilizer evidence disagree")
    _require(action_sha == work_unit.action_digest,
             "Phase-1 tuple and live work unit bind different target actions")
    # Phase 1 uses a compact streaming digest encoding while the live kernel
    # binds selected columns too.  Recompute the public Phase-1 digest from the
    # exact supplied domains so this connection does not rely on a string copy.
    try:
        from u3_phase1 import active_domain_digest, canonical_matching_key

        replayed_active_digest = active_domain_digest(record.one_goal_domains)
        replayed_matching_key = canonical_matching_key(work_unit.matching)
    except (ImportError, AttributeError, IndexError, TypeError, ValueError) as exc:
        raise U3LiveError("cannot replay the Phase-1 canonical record") from exc
    _require(replayed_active_digest == expected_active_digest,
             "Phase-1 active-domain digest fails replay")
    goal_order = tuple(goal_incidence_index().goal_coordinates)
    try:
        expected_concrete_matching = tuple(
            tuple(sorted((goal_order[left], goal_order[right])))
            for left, right in expected_phase1_matching_key
        )
    except (IndexError, TypeError, ValueError) as exc:
        raise U3LiveError("Phase-1 matching key is malformed") from exc
    _require(replayed_matching_key == expected_phase1_matching_key
             and work_unit.matching == expected_concrete_matching,
             "matching is not the declared Phase-1 canonical representative")
    _require(work_unit.seed_indices == work_unit.seed_tuple_canonical_key,
             "seed tuple is not canonical under its matching stabilizer")
    if not work_unit.canonical_orbit_root:
        work_unit = replace(
            work_unit,
            matching_canonical_key=work_unit.matching,
            seed_tuple_canonical_key=work_unit.seed_indices,
            canonical_orbit_root=True,
        )
    return work_unit


@dataclass(frozen=True, slots=True)
class LiveSearchConfig:
    """Feature flags and deterministic ordering bound into every state."""

    mode: str = "clean-signable"
    ordering_policy: str = "hybrid-v1"
    enable_odd_111: bool = True
    enable_typed_capacity: bool = True
    enable_residual_span: bool = True
    span_activation_remaining: int = 8
    enable_partial_sign: bool = True
    enable_local_energy: bool = True
    enable_symmetry_reduction: bool = True
    fringe_threshold: int = 2
    _configuration_digest: str = field(init=False, repr=False)

    def __post_init__(self) -> None:
        _require(self.mode in ("clean-signable", "clean-complete", "gf2-complete"),
                 "unknown live search mode")
        _require(self.ordering_policy in ORDERING_POLICIES,
                 "unknown live ordering policy")
        _require(all(type(value) is bool for value in (
            self.enable_odd_111, self.enable_typed_capacity,
            self.enable_residual_span, self.enable_partial_sign,
            self.enable_local_energy, self.enable_symmetry_reduction,
        )), "live feature flags must be booleans")
        _require(type(self.span_activation_remaining) is int
                 and self.span_activation_remaining >= 0,
                 "span activation depth must be nonnegative")
        _require(type(self.fringe_threshold) is int
                 and self.fringe_threshold == 2,
                 "the mandatory exact fringe threshold is fixed at two")
        _require(not self.enable_local_energy or self.enable_partial_sign,
                 "local energy requires the partial sign projection")
        object.__setattr__(self, "_configuration_digest", stable_digest(self.to_data()))

    @property
    def digest(self) -> str:
        return self._configuration_digest

    def to_data(self) -> dict[str, object]:
        return {
            "schema_version": LIVE_SCHEMA_VERSION,
            "kind": "u3_live_search_configuration",
            "runtime_artifact_sha256": live_runtime_artifact_digest(),
            "runtime_artifacts": dict(live_runtime_artifact_bindings()),
            "mode": self.mode,
            "ordering_policy": self.ordering_policy,
            "ordering_contract": dict(live_ordering_service_contract()),
            "odd_111": self.enable_odd_111,
            "typed_capacity": self.enable_typed_capacity,
            "residual_span": self.enable_residual_span,
            "span_activation_remaining": self.span_activation_remaining,
            "partial_sign": self.enable_partial_sign,
            "local_energy": self.enable_local_energy,
            "symmetry_reduction": self.enable_symmetry_reduction,
            "fringe_threshold": self.fringe_threshold,
            "active_domain_propagation": True,
            "clean_overflow_and_quota_guards": True,
            "junk_unit_propagation": True,
            "conservative_closure": True,
            "closed_unpinned_component_telemetry": True,
            "closed_unpinned_component_reduction": False,
            "dirty_continuation_policy": (
                "enumerated_in_declared_q_goal_zero_gf2_scope"
                if self.mode == "gf2-complete" else
                "outside_declared_clean_scope_and_recorded_unsearched_when_no_"
                "gf2_transfer_queue_is_attached"
            ),
            "fringe_bypass_allowed": False,
        }


@dataclass(frozen=True, slots=True)
class LiveRejection:
    """One typed, replay-scoped rejection from the live kernel."""

    rule: str
    proof_scope: str
    state_key: str
    active_domain_digest: str
    evidence: tuple[tuple[str, object], ...]
    selected: tuple[int, ...] = ()
    explicit_path: tuple[int, ...] = ()

    def __post_init__(self) -> None:
        _require(type(self.rule) is str and self.rule
                 and type(self.proof_scope) is str and self.proof_scope,
                 "live rejection rule and scope must be nonempty")
        _require(type(self.evidence) is tuple,
                 "live rejection evidence must be a canonical tuple")
        _require(type(self.state_key) is str and len(self.state_key) == 64
                 and type(self.active_domain_digest) is str
                 and len(self.active_domain_digest) == 64,
                 "live rejection state and active-domain digests are malformed")
        _require(self.selected == tuple(sorted(set(self.selected)))
                 and all(type(value) is int and 0 <= value < 91_125
                         for value in self.selected),
                 "live rejection selected support is malformed")
        _require(type(self.explicit_path) is tuple
                 and len(set(self.explicit_path)) == len(self.explicit_path)
                 and set(self.explicit_path) <= set(self.selected),
                 "live rejection replay path is malformed")

    @property
    def certificate_digest(self) -> str:
        """Content digest for this replayable rejection certificate."""

        return stable_digest(self.to_data(include_digest=False))

    def to_data(self, *, include_digest: bool = True) -> dict[str, object]:
        data: dict[str, object] = {
            "schema_version": LIVE_SCHEMA_VERSION,
            "kind": "u3_live_typed_rejection",
            "rule": self.rule,
            "proof_scope": self.proof_scope,
            "state_key": self.state_key,
            "active_domain_sha256": self.active_domain_digest,
            "selected_support": list(self.selected),
            "explicit_replay_path": list(self.explicit_path),
            "evidence": {key: value for key, value in self.evidence},
        }
        if include_digest:
            data["certificate_sha256"] = self.certificate_digest
        return data


@dataclass(frozen=True, slots=True)
class PartialCellNode:
    cell: int
    multiplicity: int
    goal: bool
    closed: bool
    incident_columns: tuple[int, ...]


@dataclass(frozen=True, slots=True)
class PartialIncidence:
    """The selected gadget/cell incidence object at one live state."""

    selected_columns: tuple[int, ...]
    cell_nodes: tuple[PartialCellNode, ...]
    goal_pins: tuple[tuple[int, int], ...]
    open_boundary_occurrences: tuple[tuple[int, int], ...]
    closed_twofold_junk_edges: tuple[tuple[int, int, int], ...]
    explicit_higher_even_cells: tuple[int, ...]
    closed_unpinned_components: tuple[tuple[int, ...], ...]


@dataclass(frozen=True, slots=True)
class ResidualSpanState:
    active_count: int
    rank: int
    residual_in_span: bool
    left_witness: int | None
    basis_digest: str


@dataclass(frozen=True, slots=True)
class LiveState:
    """Immutable propagated state; every derived field is replayable."""

    selected: tuple[int, ...]
    explicit_path: tuple[int, ...]
    one_goal_domains: tuple[TypedCandidateDomain, ...]
    zero_goal_candidates: tuple[int, ...]
    remaining_z: int
    last_explicit_zero: int
    residual: int
    multiplicities: tuple[tuple[int, int], ...]
    saturated_cells: tuple[int, ...]
    odd_junk_cells: tuple[int, ...]
    closed_cells: tuple[int, ...]
    forced_columns: tuple[int, ...]
    active_domain_digest: str
    active_touching_index_digest: str
    selected_111_parity: int
    reachable_final_111_parities: tuple[int, ...]
    junk_capacity: int
    incidence: PartialIncidence
    projected_sign: ProjectedSignState | None
    residual_span: ResidualSpanState | None
    local_energy: int | None
    local_feasible_set_sizes: tuple[int, ...] | None
    stabilizer_order: int
    stabilizer_digest: str
    work_unit_key: str
    configuration_digest: str

    @property
    def remaining_weight(self) -> int:
        return len(self.one_goal_domains) + self.remaining_z

    @property
    def terminal(self) -> bool:
        return self.remaining_weight == 0

    @property
    def multiplicity_map(self) -> dict[int, int]:
        return dict(self.multiplicities)

    @property
    def state_key(self) -> str:
        return stable_digest({
            "kind": "u3_live_propagated_state",
            "selected": list(self.selected),
            "explicit_path": list(self.explicit_path),
            "domains": [[domain.goal_cell, list(domain.candidates)]
                        for domain in self.one_goal_domains],
            "zero_candidates": list(self.zero_goal_candidates),
            "remaining_z": self.remaining_z,
            "last_explicit_zero": self.last_explicit_zero,
            "residual_hex": hex(self.residual),
            "multiplicities": [list(item) for item in self.multiplicities],
            "active_domain_sha256": self.active_domain_digest,
            "active_touching_index_sha256": self.active_touching_index_digest,
            "work_unit_key": self.work_unit_key,
            "configuration_sha256": self.configuration_digest,
        })


@dataclass(frozen=True, slots=True)
class LiveTransition:
    state: LiveState | None
    rejection: LiveRejection | None
    newly_forced: tuple[int, ...]

    def __post_init__(self) -> None:
        _require((self.state is None) != (self.rejection is None),
                 "live transition must contain exactly one state or rejection")


@dataclass(frozen=True, slots=True)
class LiveRuleMetrics:
    """Calls, sound prunes, and elapsed time for one config-bound rule."""

    rule: str
    enabled: bool
    calls: int
    prunes: int
    elapsed_ns: int

    def __post_init__(self) -> None:
        _require(self.rule in LIVE_STRUCTURAL_RULES or self.rule == "fringe-takeover",
                 "unknown live rule metric")
        _require(type(self.enabled) is bool
                 and all(type(value) is int and value >= 0
                         for value in (self.calls, self.prunes, self.elapsed_ns))
                 and self.prunes <= self.calls,
                 "live rule metric counters are malformed")

    def to_data(self) -> dict[str, object]:
        return {
            "rule": self.rule,
            "enabled": self.enabled,
            "calls": self.calls,
            "prunes": self.prunes,
            "elapsed_ns": self.elapsed_ns,
        }


@dataclass(frozen=True, slots=True)
class _OrderingPreview:
    """Metric-only exact propagation result for one possible explicit edge."""

    accepted: bool
    selected: tuple[int, ...]
    one_goal_domains: tuple[TypedCandidateDomain, ...]
    zero_goal_candidates: tuple[int, ...]
    remaining_z: int
    residual: int
    multiplicities: tuple[tuple[int, int], ...]
    closed_cells: tuple[int, ...]
    active_candidates: tuple[int, ...]
    newly_forced: tuple[int, ...]


def _active_digest(
    domains: Sequence[TypedCandidateDomain],
    zero_candidates: Sequence[int],
    remaining_z: int,
    selected: Sequence[int],
) -> str:
    return stable_digest({
        "kind": "u3_live_active_typed_domains",
        "one_goal": [[domain.goal_cell, list(domain.candidates)]
                     for domain in domains],
        "zero_goal": list(zero_candidates),
        "remaining_z": remaining_z,
        "selected": list(selected),
    })


def _basis(rows: Iterable[int]) -> dict[int, int]:
    basis: dict[int, int] = {}
    for source in rows:
        value = source
        while value:
            pivot = value.bit_length() - 1
            if pivot in basis:
                value ^= basis[pivot]
            else:
                basis[pivot] = value
                break
    for pivot in sorted(basis):
        for other in tuple(basis):
            if other != pivot and ((basis[other] >> pivot) & 1):
                basis[other] ^= basis[pivot]
    return basis


def residual_span_state(
    active_masks: Sequence[int], residual: int, *, width: int = 729
) -> ResidualSpanState:
    """Return exact span membership and an orthogonal left witness."""

    _require(type(residual) is int and 0 <= residual < (1 << width),
             "span residual is outside the declared coordinate space")
    rows = tuple(active_masks)
    _require(all(type(row) is int and 0 < row < (1 << width) for row in rows),
             "active span masks are malformed")
    basis = _basis(rows)
    remainder = residual
    while remainder:
        pivot = remainder.bit_length() - 1
        if pivot not in basis:
            break
        remainder ^= basis[pivot]
    in_span = remainder == 0
    witness = None
    if not in_span:
        pivots = set(basis)
        for free in range(width):
            if free in pivots:
                continue
            candidate = 1 << free
            for pivot, row in basis.items():
                if (row >> free) & 1:
                    candidate ^= 1 << pivot
            if (candidate & residual).bit_count() & 1:
                witness = candidate
                break
        _require(witness is not None
                 and all(not ((witness & row).bit_count() & 1) for row in rows)
                 and ((witness & residual).bit_count() & 1),
                 "residual span failure did not produce an orthogonal witness")
    digest = stable_digest({
        "kind": "u3_active_residual_span_basis",
        "width": width,
        "basis_rows_hex": [hex(basis[pivot]) for pivot in sorted(basis)],
    })
    return ResidualSpanState(len(rows), len(basis), in_span, witness, digest)


class LiveCompletionKernel:
    """Fixed-point active-domain transitions for one canonical work unit."""

    def __init__(self, work_unit: LiveWorkUnit, config: LiveSearchConfig) -> None:
        _require(type(work_unit) is LiveWorkUnit
                 and type(config) is LiveSearchConfig,
                 "live kernel requires exact work-unit and configuration records")
        _require(config.mode == work_unit.branch.mode,
                 "live configuration mode differs from the branch mode")
        self.work_unit = work_unit
        self.config = config
        self.records = compile_columns()
        _, _, self.goal_mask, _ = raw_dictionary()
        self.goal_cells = tuple(cell for cell in range(729)
                                if (self.goal_mask >> cell) & 1)
        self.seed_ports = frozenset(
            cell for index in work_unit.seed_indices
            for cell in self.records[index].junk_cells
        )
        clean = config.mode in ("clean-complete", "clean-signable")
        self._rule_enabled = {
            "clean-multiplicity-overflow": clean,
            "typed-domain-quota-failure": True,
            "junk-unit-domain-empty": True,
            "junk-unit-force": True,
            "closure": True,
            "odd-111-unreachable": clean and config.enable_odd_111,
            "typed-junk-capacity": config.enable_typed_capacity,
            "closed-unpinned-component-observed": True,
            "residual-outside-active-span": config.enable_residual_span,
            "partial-sign-charged-dependency": (
                clean and config.enable_partial_sign
            ),
        }
        self._rule_counters = {
            rule: [0, 0, 0] for rule in LIVE_STRUCTURAL_RULES
        }
        # Ordering previews deliberately run outside the executed-rule
        # counters.  Keep only one state's previews: search consumes the same
        # state for choose/order/orbit calls and then moves on.
        self._ordering_preview_state: LiveState | None = None
        self._ordering_preview_cache: dict[int, _OrderingPreview] = {}
        self._ordering_score_cache: dict[tuple[str, int], tuple[int, ...]] = {}
        self._ordering_parent_rank: int | None = None
        self._ordering_parent_sign_rows: int | None = None

    def _record_rule(
        self, rule: str, started_ns: int, *, pruned: bool = False
    ) -> None:
        _require(rule in self._rule_counters,
                 "live kernel attempted to record an unknown rule")
        counters = self._rule_counters[rule]
        counters[0] += 1
        counters[1] += int(pruned)
        counters[2] += max(0, perf_counter_ns() - started_ns)

    def rule_metrics(self) -> tuple[LiveRuleMetrics, ...]:
        """Snapshot separate rule calls/prunes/timing for this kernel interval."""

        return tuple(
            LiveRuleMetrics(
                rule,
                self._rule_enabled[rule],
                self._rule_counters[rule][0],
                self._rule_counters[rule][1],
                self._rule_counters[rule][2],
            )
            for rule in LIVE_STRUCTURAL_RULES
        )

    def _rejection(
        self,
        rule: str,
        active_digest: str,
        selected: Sequence[int],
        explicit_path: Sequence[int],
        evidence: Mapping[str, object],
        *,
        proof_scope: str | None = None,
    ) -> LiveTransition:
        state_key = stable_digest({
            "kind": "u3_live_rejected_prefix",
            "selected": list(sorted(selected)),
            "explicit_path": list(explicit_path),
            "active_domain_sha256": active_digest,
            "work_unit_key": self.work_unit.work_unit_key,
            "configuration_sha256": self.config.digest,
        })
        return LiveTransition(None, LiveRejection(
            rule,
            self.work_unit.branch.proof_scope if proof_scope is None else proof_scope,
            state_key,
            active_digest,
            tuple(sorted(evidence.items())),
            tuple(sorted(selected)),
            tuple(explicit_path),
        ), ())

    def root(self) -> LiveTransition:
        selected = self.work_unit.seed_indices
        residual = self.goal_mask
        counts: dict[int, int] = {}
        for index in selected:
            residual ^= self.records[index].expansion_mask
            for cell in self.records[index].box_cells:
                counts[cell] = counts.get(cell, 0) + 1
        return self._settle(
            selected=selected,
            explicit_path=(),
            domains=self.work_unit.one_goal_domains,
            zero_candidates=self.work_unit.zero_goal_candidates,
            remaining_z=self.work_unit.branch.z,
            last_explicit_zero=-1,
            residual=residual,
            counts=counts,
            forced_history=(),
        )

    def apply(self, state: LiveState, candidate: int) -> LiveTransition:
        """Commit one explicit deterministic choice, then propagate fully."""

        _require(type(state) is LiveState
                 and state.work_unit_key == self.work_unit.work_unit_key
                 and state.configuration_digest == self.config.digest,
                 "live state belongs to a different kernel")
        _require(type(candidate) is int and candidate not in state.selected,
                 "live choice must be an unselected exact column")
        domains = state.one_goal_domains
        zero = state.zero_goal_candidates
        in_domains = [domain for domain in domains if candidate in domain.candidates]
        is_zero = candidate in zero and state.remaining_z > 0
        _require(len(in_domains) + int(is_zero) == 1,
                 "candidate is not in exactly one active typed decision")
        return self._commit_and_settle(
            state.selected,
            state.explicit_path,
            domains,
            zero,
            state.remaining_z,
            state.last_explicit_zero,
            state.residual,
            state.multiplicity_map,
            state.forced_columns,
            candidate,
            forced=False,
        )

    def _commit_and_settle(
        self,
        selected: Sequence[int],
        explicit_path: Sequence[int],
        domains: Sequence[TypedCandidateDomain],
        zero_candidates: Sequence[int],
        remaining_z: int,
        last_explicit_zero: int,
        residual: int,
        counts: Mapping[int, int],
        forced_history: Sequence[int],
        candidate: int,
        *,
        forced: bool,
    ) -> LiveTransition:
        selected_set = set(selected)
        _require(candidate not in selected_set, "live transition repeats a column")
        next_domains = tuple(domain for domain in domains
                             if candidate not in domain.candidates)
        belonged_to_one = len(next_domains) != len(tuple(domains))
        next_zero = tuple(zero_candidates)
        next_remaining_z = remaining_z
        next_last_zero = last_explicit_zero
        if not belonged_to_one:
            _require(candidate in next_zero and next_remaining_z > 0,
                     "live candidate belongs to no available typed bucket")
            next_remaining_z -= 1
            if not forced:
                _require(candidate > next_last_zero,
                         "explicit zero-goal choices must be increasing")
                next_last_zero = candidate
        next_zero = tuple(value for value in next_zero if value != candidate)
        if next_last_zero >= 0:
            next_zero = tuple(value for value in next_zero
                              if value > next_last_zero or value in selected_set)
        next_counts = dict(counts)
        record = self.records[candidate]
        for cell in record.box_cells:
            next_counts[cell] = next_counts.get(cell, 0) + 1
        return self._settle(
            selected=tuple(sorted((*selected, candidate))),
            explicit_path=(tuple(explicit_path) if forced
                           else tuple((*explicit_path, candidate))),
            domains=next_domains,
            zero_candidates=next_zero,
            remaining_z=next_remaining_z,
            last_explicit_zero=next_last_zero,
            residual=residual ^ record.expansion_mask,
            counts=next_counts,
            forced_history=tuple((*forced_history, candidate)) if forced
                           else tuple(forced_history),
        )

    def _filter_domains(
        self,
        selected: tuple[int, ...],
        domains: Sequence[TypedCandidateDomain],
        zero_candidates: Sequence[int],
        remaining_z: int,
        counts: Mapping[int, int],
    ) -> tuple[tuple[TypedCandidateDomain, ...], tuple[int, ...], tuple[int, ...]]:
        clean = self.config.mode in ("clean-complete", "clean-signable")
        saturated = tuple(sorted(
            cell for cell, multiplicity in counts.items()
            if clean and multiplicity == (1 if (self.goal_mask >> cell) & 1 else 2)
        ))
        saturated_set = set(saturated)
        selected_set = set(selected)

        def legal(candidate: int) -> bool:
            return candidate not in selected_set and not (
                saturated_set & set(self.records[candidate].box_cells)
            )

        filtered_domains = tuple(
            TypedCandidateDomain(
                domain.goal_cell,
                tuple(candidate for candidate in domain.candidates if legal(candidate)),
            )
            for domain in domains
        )
        filtered_zero = tuple(candidate for candidate in zero_candidates
                              if legal(candidate)) if remaining_z else ()
        return filtered_domains, filtered_zero, saturated

    def _settle(
        self,
        *,
        selected: Sequence[int],
        explicit_path: Sequence[int],
        domains: Sequence[TypedCandidateDomain],
        zero_candidates: Sequence[int],
        remaining_z: int,
        last_explicit_zero: int,
        residual: int,
        counts: Mapping[int, int],
        forced_history: Sequence[int],
    ) -> LiveTransition:
        selected_tuple = tuple(sorted(selected))
        domain_tuple = tuple(sorted(domains, key=lambda domain: domain.goal_cell))
        zero_tuple = tuple(zero_candidates)
        active_digest = _active_digest(
            domain_tuple, zero_tuple, remaining_z, selected_tuple
        )
        clean = self.config.mode in ("clean-complete", "clean-signable")
        if clean:
            started = perf_counter_ns()
            overflow = tuple(sorted(
                (cell, multiplicity) for cell, multiplicity in counts.items()
                if multiplicity > (1 if (self.goal_mask >> cell) & 1 else 2)
            ))
            self._record_rule(
                "clean-multiplicity-overflow", started, pruned=bool(overflow)
            )
            if overflow:
                return self._rejection(
                    "clean-multiplicity-overflow", active_digest, selected_tuple,
                    explicit_path,
                    {"overflow": [list(item) for item in overflow]},
                )

        started = perf_counter_ns()
        filtered_domains, filtered_zero, saturated = self._filter_domains(
            selected_tuple, domain_tuple, zero_tuple, remaining_z, counts
        )
        active_digest = _active_digest(
            filtered_domains, filtered_zero, remaining_z, selected_tuple
        )
        empty_goals = tuple(domain.goal_cell for domain in filtered_domains
                            if not domain.candidates)
        quota_failed = bool(empty_goals or len(filtered_zero) < remaining_z)
        self._record_rule(
            "typed-domain-quota-failure", started, pruned=quota_failed
        )
        if quota_failed:
            return self._rejection(
                "typed-domain-quota-failure", active_digest, selected_tuple,
                explicit_path,
                {"empty_goal_domains": list(empty_goals),
                 "remaining_z": remaining_z,
                 "active_zero_candidates": len(filtered_zero)},
            )

        active = tuple(sorted(set(
            candidate for domain in filtered_domains for candidate in domain.candidates
        ) | (set(filtered_zero) if remaining_z else set())))
        touching_by_cell: list[list[int]] = [[] for _ in range(729)]
        for candidate in active:
            for cell in self.records[candidate].box_cells:
                touching_by_cell[cell].append(candidate)
        touching_index_digest = stable_digest({
            "kind": "u3_live_inverted_cell_to_active_candidate_index",
            "active_domain_sha256": active_digest,
            "reconstruction": "compiled_box_cells_in_increasing_candidate_order",
            "touching": [values for values in touching_by_cell],
        })
        odd_junk = tuple(sorted(
            cell for cell, multiplicity in counts.items()
            if not ((self.goal_mask >> cell) & 1) and (multiplicity & 1)
        ))
        started = perf_counter_ns()
        forced_candidates = []
        empty_unit: tuple[int, int] | None = None
        for cell in odd_junk:
            touching = tuple(touching_by_cell[cell])
            if not touching:
                empty_unit = (cell, counts[cell])
                break
            if len(touching) == 1:
                forced_candidates.append(touching[0])
        self._record_rule(
            "junk-unit-domain-empty", started, pruned=empty_unit is not None
        )
        if empty_unit is not None:
            return self._rejection(
                "junk-unit-domain-empty", active_digest, selected_tuple,
                explicit_path,
                {"odd_junk_cell": empty_unit[0],
                 "multiplicity": empty_unit[1]},
            )
        if forced_candidates:
            started = perf_counter_ns()
            forced_candidate = min(set(forced_candidates))
            self._record_rule("junk-unit-force", started)
            transition = self._commit_and_settle(
                selected_tuple,
                explicit_path,
                filtered_domains,
                filtered_zero,
                remaining_z,
                last_explicit_zero,
                residual,
                counts,
                forced_history,
                forced_candidate,
                forced=True,
            )
            if transition.state is not None:
                newly = tuple(value for value in transition.state.forced_columns
                              if value not in set(forced_history))
                return LiveTransition(transition.state, None, newly)
            return transition

        started = perf_counter_ns()
        relevant_cells = set(counts) | set(self.goal_cells)
        closed = tuple(sorted(
            cell for cell in relevant_cells if not touching_by_cell[cell]
        ))
        self._record_rule("closure", started)

        started = perf_counter_ns()
        selected_111 = sum(self.records[index].profile == "111"
                           for index in selected_tuple) & 1
        reachable = self._reachable_111(filtered_domains, filtered_zero, remaining_z)
        final_parities = tuple(sorted({selected_111 ^ value for value in reachable}))
        odd_pruned = bool(
            clean and self.config.enable_odd_111 and 1 not in final_parities
        )
        self._record_rule("odd-111-unreachable", started, pruned=odd_pruned)
        if odd_pruned:
            return self._rejection(
                "odd-111-unreachable", active_digest, selected_tuple,
                explicit_path,
                {"selected_parity": selected_111,
                 "reachable_final_parities": list(final_parities)},
            )

        started = perf_counter_ns()
        capacity = self._junk_capacity(filtered_domains, filtered_zero, remaining_z)
        junk_residual_weight = pop(residual & ~self.goal_mask)
        capacity_pruned = bool(
            self.config.enable_typed_capacity and junk_residual_weight > capacity
        )
        self._record_rule("typed-junk-capacity", started, pruned=capacity_pruned)
        if capacity_pruned:
            return self._rejection(
                "typed-junk-capacity", active_digest, selected_tuple,
                explicit_path,
                {"junk_residual_weight": junk_residual_weight,
                 "proved_capacity": capacity},
            )

        started = perf_counter_ns()
        incidence = self._partial_incidence(selected_tuple, counts, set(closed))
        self._record_rule("closed-unpinned-component-observed", started)
        span = None
        if (self.config.enable_residual_span
                and len(filtered_domains) + remaining_z
                <= self.config.span_activation_remaining):
            started = perf_counter_ns()
            span = residual_span_state(
                tuple(self.records[index].expansion_mask for index in active),
                residual,
            )
            self._record_rule(
                "residual-outside-active-span",
                started,
                pruned=not span.residual_in_span,
            )
            if not span.residual_in_span:
                return self._rejection(
                    "residual-outside-active-span", active_digest, selected_tuple,
                    explicit_path,
                    {"active_count": span.active_count, "rank": span.rank,
                     "left_witness_hex": hex(span.left_witness or 0),
                     "basis_sha256": span.basis_digest},
                )

        projected = None
        energy = None
        feasible_sizes = None
        if clean and self.config.enable_partial_sign:
            started = perf_counter_ns()
            terms = tuple(term_from_column_record(self.records[index])
                          for index in selected_tuple)
            projected = build_projected_sign_state(
                terms,
                self.goal_cells,
                closed,
                active_domain_digest=active_digest,
                branch_digest=stable_digest(self.work_unit.branch.to_data()),
            )
            if not projected.feasible and self.config.mode == "clean-signable":
                certificate = projected.charged_dependency
                _require(certificate is not None,
                         "infeasible partial sign state omitted its dependency")
                rebuild_and_verify_partial_dependency(
                    terms,
                    self.goal_cells,
                    closed,
                    active_domain_digest=active_digest,
                    branch_digest=stable_digest(self.work_unit.branch.to_data()),
                    certificate=certificate,
                )
                self._record_rule(
                    "partial-sign-charged-dependency", started, pruned=True
                )
                return self._rejection(
                    "partial-sign-charged-dependency",
                    active_digest,
                    selected_tuple,
                    explicit_path,
                    {"partial_system_sha256": projected.system_digest,
                     "charged_dependency": certificate.to_data()},
                    proof_scope="clean-signable completion subtree of this active domain",
                )
            if projected.feasible and self.config.enable_local_energy:
                energy, feasible_sizes = local_energy_lower_bound(projected)
            self._record_rule("partial-sign-charged-dependency", started)

        stabilizer = word_stabilizer(selected_tuple)
        stabilizer_digest = stable_digest({
            "kind": "u3_live_word_stabilizer",
            "selected": list(selected_tuple),
            "goal_actions": [list(element.goal_permutation())
                             for element in stabilizer],
        })
        state = LiveState(
            selected_tuple,
            tuple(explicit_path),
            filtered_domains,
            filtered_zero,
            remaining_z,
            last_explicit_zero,
            residual,
            tuple(sorted(counts.items())),
            saturated,
            odd_junk,
            closed,
            tuple(forced_history),
            active_digest,
            touching_index_digest,
            selected_111,
            final_parities,
            capacity,
            incidence,
            projected,
            span,
            energy,
            feasible_sizes,
            len(stabilizer),
            stabilizer_digest,
            self.work_unit.work_unit_key,
            self.config.digest,
        )
        if state.terminal:
            if state.residual != 0:
                return self._rejection(
                    "terminal-syndrome-mismatch", active_digest, selected_tuple,
                    explicit_path,
                    {"residual_hex": hex(state.residual)},
                )
            if clean and any(
                multiplicity != (1 if (self.goal_mask >> cell) & 1 else 2)
                for cell, multiplicity in state.multiplicities
            ):
                # Untouched junk cells are absent and correctly have zero
                # multiplicity; every touched junk cell must be exactly two.
                bad = [(cell, multiplicity) for cell, multiplicity
                       in state.multiplicities
                       if ((self.goal_mask >> cell) & 1 and multiplicity != 1)
                       or (not ((self.goal_mask >> cell) & 1)
                           and multiplicity != 2)]
                if bad:
                    return self._rejection(
                        "terminal-clean-multiplicity-failure",
                        active_digest,
                        selected_tuple,
                        explicit_path,
                        {"bad_cells": [list(item) for item in bad]},
                    )
        return LiveTransition(state, None, ())

    def _reachable_111(
        self,
        domains: Sequence[TypedCandidateDomain],
        zero_candidates: Sequence[int],
        remaining_z: int,
    ) -> set[int]:
        reachable = {0}
        for domain in domains:
            choices = {int(self.records[index].profile == "111")
                       for index in domain.candidates}
            reachable = {left ^ right for left in reachable for right in choices}
        zero_dp = [{0}] + [set() for _ in range(remaining_z)]
        for candidate in zero_candidates:
            parity = int(self.records[candidate].profile == "111")
            for count in range(remaining_z, 0, -1):
                zero_dp[count].update(value ^ parity
                                      for value in zero_dp[count - 1])
        return {left ^ right for left in reachable for right in zero_dp[remaining_z]}

    def _junk_capacity(
        self,
        domains: Sequence[TypedCandidateDomain],
        zero_candidates: Sequence[int],
        remaining_z: int,
    ) -> int:
        capacity = sum(max(len(self.records[index].junk_cells)
                           for index in domain.candidates)
                       for domain in domains)
        if remaining_z:
            widths = sorted((len(self.records[index].junk_cells)
                             for index in zero_candidates), reverse=True)
            capacity += sum(widths[:remaining_z])
        return capacity

    def _partial_incidence(
        self,
        selected: tuple[int, ...],
        counts: Mapping[int, int],
        closed: set[int],
    ) -> PartialIncidence:
        by_cell: dict[int, list[int]] = {}
        for index in selected:
            for cell in self.records[index].box_cells:
                by_cell.setdefault(cell, []).append(index)
        nodes = tuple(PartialCellNode(
            cell,
            counts[cell],
            bool((self.goal_mask >> cell) & 1),
            cell in closed,
            tuple(sorted(by_cell[cell])),
        ) for cell in sorted(by_cell))
        pins = tuple(sorted(
            (cell, columns[0]) for cell, columns in by_cell.items()
            if (self.goal_mask >> cell) & 1 and len(columns) == 1
        ))
        open_boundary = tuple(sorted(
            (column, cell) for cell, columns in by_cell.items()
            if cell not in closed for column in columns
        ))
        edges = tuple(sorted(
            (cell, *sorted(columns)) for cell, columns in by_cell.items()
            if cell in closed and not ((self.goal_mask >> cell) & 1)
            and len(columns) == 2
        ))
        higher = tuple(sorted(
            cell for cell, columns in by_cell.items()
            if not ((self.goal_mask >> cell) & 1) and len(columns) > 2
            and not (len(columns) & 1)
        ))
        components = self._closed_unpinned_components(selected, by_cell, closed)
        return PartialIncidence(
            selected, nodes, pins, open_boundary, edges, higher, components
        )

    def _closed_unpinned_components(
        self,
        selected: tuple[int, ...],
        by_cell: Mapping[int, list[int]],
        closed: set[int],
    ) -> tuple[tuple[int, ...], ...]:
        adjacency = {index: set() for index in selected}
        for cell, columns in by_cell.items():
            if (cell in closed and not ((self.goal_mask >> cell) & 1)
                    and len(columns) == 2):
                left, right = columns
                adjacency[left].add(right)
                adjacency[right].add(left)
        unseen = set(selected)
        output = []
        while unseen:
            start = min(unseen)
            stack = [start]
            component = set()
            while stack:
                current = stack.pop()
                if current in component:
                    continue
                component.add(current)
                unseen.discard(current)
                stack.extend(adjacency[current] - component)
            touched = {cell for index in component
                       for cell in self.records[index].box_cells}
            if any((self.goal_mask >> cell) & 1 for cell in touched):
                continue
            if not touched <= closed:
                continue
            if any(len(by_cell[cell]) != 2
                   or not set(by_cell[cell]) <= component for cell in touched):
                continue
            output.append(tuple(sorted(component)))
        return tuple(sorted(output))

    def _prepare_ordering_cache(self, state: LiveState) -> None:
        if self._ordering_preview_state is not state:
            self._ordering_preview_state = state
            self._ordering_preview_cache.clear()
            self._ordering_score_cache.clear()
            self._ordering_parent_rank = None
            self._ordering_parent_sign_rows = None

    def _ordering_preview(
        self, state: LiveState, candidate: int
    ) -> _OrderingPreview:
        """Run the mandatory domain/unit fixed point without rule telemetry.

        Ordering is observational: it may inspect the exact propagation effect
        of an edge, but only the subsequently executed edge may increment rule
        calls, prunes, or time.  Optional arithmetic/sign cuts and stabilizer
        construction are intentionally absent from this preview.
        """

        self._prepare_ordering_cache(state)
        cached = self._ordering_preview_cache.get(candidate)
        if cached is not None:
            return cached

        selected = set(state.selected)
        domains = state.one_goal_domains
        zero = state.zero_goal_candidates
        remaining_z = state.remaining_z
        last_zero = state.last_explicit_zero
        residual = state.residual
        counts = state.multiplicity_map
        newly_forced: list[int] = []
        next_candidate = candidate
        forced = False
        clean = self.config.mode in ("clean-complete", "clean-signable")

        def finish(
            accepted: bool,
            active: Sequence[int] = (),
            closed: Sequence[int] = (),
        ) -> _OrderingPreview:
            preview = _OrderingPreview(
                accepted,
                tuple(sorted(selected)),
                tuple(domains),
                tuple(zero),
                remaining_z,
                residual,
                tuple(sorted(counts.items())),
                tuple(closed),
                tuple(active),
                tuple(newly_forced),
            )
            self._ordering_preview_cache[candidate] = preview
            return preview

        while True:
            in_domains = tuple(
                domain for domain in domains
                if next_candidate in domain.candidates
            )
            is_zero = next_candidate in zero and remaining_z > 0
            _require(len(in_domains) + int(is_zero) == 1
                     and next_candidate not in selected,
                     "ordering preview received a non-active candidate")
            if in_domains:
                domains = tuple(
                    domain for domain in domains
                    if next_candidate not in domain.candidates
                )
            else:
                remaining_z -= 1
                if not forced:
                    _require(next_candidate > last_zero,
                             "ordering preview violates increasing junk order")
                    last_zero = next_candidate
            zero = tuple(value for value in zero if value != next_candidate)
            if last_zero >= 0:
                zero = tuple(value for value in zero if value > last_zero)
            selected.add(next_candidate)
            residual ^= self.records[next_candidate].expansion_mask
            for cell in self.records[next_candidate].box_cells:
                counts[cell] = counts.get(cell, 0) + 1

            if clean and any(
                multiplicity
                > (1 if (self.goal_mask >> cell) & 1 else 2)
                for cell, multiplicity in counts.items()
            ):
                return finish(False)

            filtered_domains, filtered_zero, _ = self._filter_domains(
                tuple(sorted(selected)), domains, zero, remaining_z, counts
            )
            domains = filtered_domains
            zero = filtered_zero
            if (any(not domain.candidates for domain in domains)
                    or len(zero) < remaining_z):
                return finish(False)

            active = tuple(sorted(set(
                value for domain in domains for value in domain.candidates
            ) | (set(zero) if remaining_z else set())))
            touching_by_cell: list[list[int]] = [[] for _ in range(729)]
            for value in active:
                for cell in self.records[value].box_cells:
                    touching_by_cell[cell].append(value)
            odd_junk = tuple(
                cell for cell, multiplicity in counts.items()
                if not ((self.goal_mask >> cell) & 1) and (multiplicity & 1)
            )
            forced_candidates = []
            for cell in odd_junk:
                touching = touching_by_cell[cell]
                if not touching:
                    return finish(False, active)
                if len(touching) == 1:
                    forced_candidates.append(touching[0])
            if forced_candidates:
                next_candidate = min(set(forced_candidates))
                newly_forced.append(next_candidate)
                forced = True
                continue

            relevant_cells = set(counts) | set(self.goal_cells)
            closed = tuple(sorted(
                cell for cell in relevant_cells if not touching_by_cell[cell]
            ))
            return finish(True, active, closed)

    def _sign_row_count(
        self,
        selected: Sequence[int],
        multiplicities: Mapping[int, int],
        closed: Sequence[int],
    ) -> int:
        """Count exact original partial-sign rows activated at a fixed point."""

        rectangle_rows = sum(
            len(term_from_column_record(self.records[index]).rectangle_rows)
            for index in selected
        )
        demand_rows = sum(
            cell in multiplicities
            and multiplicities[cell]
            == (1 if (self.goal_mask >> cell) & 1 else 2)
            for cell in closed
        )
        return rectangle_rows + demand_rows

    def _decision_domains(
        self, state: LiveState
    ) -> tuple[tuple[str, int | None, tuple[int, ...]], ...]:
        domains = [
            ("one", domain.goal_cell, domain.candidates)
            for domain in state.one_goal_domains
        ]
        if state.remaining_z:
            zero = tuple(
                candidate for candidate in state.zero_goal_candidates
                if candidate > state.last_explicit_zero
            )
            _require(len(zero) >= state.remaining_z,
                     "active zero-goal decision violates its remaining quota")
            domains.append(("zero", None, zero))
        return tuple(domains)

    def _policy_candidate_score(
        self, state: LiveState, candidate: int
    ) -> tuple[int, ...]:
        """Return the declared metric tuple, excluding dictionary tie-break."""

        self._prepare_ordering_cache(state)
        policy = self.config.ordering_policy
        cache_key = (policy, candidate)
        cached = self._ordering_score_cache.get(cache_key)
        if cached is not None:
            return cached
        record = self.records[candidate]
        ports = sum(cell in self.seed_ports for cell in record.junk_cells)
        conflicts = sum(cell in set(state.odd_junk_cells)
                        for cell in record.junk_cells)
        if policy == "port-conflict-first":
            score = (ports + conflicts, ports, conflicts)
        else:
            preview = self._ordering_preview(state, candidate)
            accepted = int(preview.accepted)
            if preview.accepted:
                new_closed = len(
                    set(preview.closed_cells) - set(state.closed_cells)
                )
                forced = len(preview.newly_forced)
                closure_or_unit = new_closed + forced
                if policy == "maximum-rank-drop-first":
                    if self._ordering_parent_rank is None:
                        parent_active = set(
                            value for domain in state.one_goal_domains
                            for value in domain.candidates
                        ) | (set(state.zero_goal_candidates)
                             if state.remaining_z else set())
                        self._ordering_parent_rank = len(_basis(
                            self.records[value].expansion_mask
                            for value in parent_active
                        ))
                    child_rank = len(_basis(
                        self.records[value].expansion_mask
                        for value in preview.active_candidates
                    ))
                    score = (accepted, self._ordering_parent_rank - child_rank)
                else:
                    if self._ordering_parent_sign_rows is None:
                        self._ordering_parent_sign_rows = self._sign_row_count(
                            state.selected,
                            state.multiplicity_map,
                            state.closed_cells,
                        )
                    child_sign_rows = self._sign_row_count(
                        preview.selected,
                        dict(preview.multiplicities),
                        preview.closed_cells,
                    )
                    sign_activation = (
                        child_sign_rows - self._ordering_parent_sign_rows
                    )
                    if policy == "maximum-closure-first":
                        score = (
                            accepted, closure_or_unit, forced, new_closed,
                            conflicts,
                        )
                    elif policy == "maximum-sign-row-first":
                        score = (
                            accepted, sign_activation, closure_or_unit,
                            forced, new_closed,
                        )
                    else:
                        score = (
                            accepted, closure_or_unit, conflicts, ports,
                            sign_activation, forced, new_closed,
                        )
            else:
                # A rejected edge has no successor active pool, closure set,
                # or projected sign system.  Sort it after measured successors
                # rather than inventing a metric for a nonexistent state.
                width = {
                    "maximum-rank-drop-first": 2,
                    "maximum-closure-first": 5,
                    "maximum-sign-row-first": 5,
                }.get(policy, 7)
                score = (0,) * width
        self._ordering_score_cache[cache_key] = score
        return score

    def choose_domain(self, state: LiveState) -> tuple[str, int | None]:
        """Return ``('one', goal)`` or ``('zero', None)`` deterministically."""

        _require(type(state) is LiveState and not state.terminal,
                 "domain choice requires a nonterminal live state")
        decisions = self._decision_domains(state)
        _require(decisions, "nonterminal live state has no typed decision")
        policy = self.config.ordering_policy
        if policy == "dictionary-index":
            # Exact Plan-6 control: cover the least remaining goal first and
            # defer the increasing zero-goal combination until goals are done.
            one = tuple(item for item in decisions if item[0] == "one")
            if one:
                return min(one, key=lambda item: int(item[1]))[:2]
            return "zero", None
        if policy == "smallest-domain-first":
            chosen = min(
                decisions,
                key=lambda item: (
                    len(item[2]),
                    0 if item[0] == "one" else 1,
                    -1 if item[1] is None else item[1],
                ),
            )
            return chosen[:2]

        def domain_score(
            item: tuple[str, int | None, tuple[int, ...]],
        ) -> tuple[int, ...]:
            bucket, goal, candidates = item
            best = max(self._policy_candidate_score(state, candidate)
                       for candidate in candidates)
            return (*best, -len(candidates),
                    int(bucket == "one"),
                    -729 if goal is None else -goal)

        chosen = max(decisions, key=domain_score)
        return chosen[:2]

    def ordered_candidates(self, state: LiveState) -> tuple[int, ...]:
        bucket, goal = self.choose_domain(state)
        if bucket == "one":
            domain = next(domain for domain in state.one_goal_domains
                          if domain.goal_cell == goal)
            candidates = domain.candidates
        else:
            candidates = tuple(candidate for candidate in state.zero_goal_candidates
                               if candidate > state.last_explicit_zero)
        if self.config.ordering_policy in (
            "dictionary-index", "smallest-domain-first"
        ):
            return candidates

        def score(index: int) -> tuple[int, ...]:
            measured = self._policy_candidate_score(state, index)
            return (*(-value for value in measured), index)

        return tuple(sorted(candidates, key=score))

    def candidate_orbits(
        self, state: LiveState
    ) -> tuple[tuple[int, tuple[int, ...]], ...]:
        """Partition the next domain under the verified partial-state stabilizer.

        Restricted integration samples are intentionally enumerated without a
        quotient because their caller-chosen distractor sets need not be
        invariant under the target action.
        """

        ordered = self.ordered_candidates(state)
        if (not self.config.enable_symmetry_reduction
                or not self.work_unit.full_compiled_domains):
            return tuple((candidate, (candidate,)) for candidate in ordered)
        # Increasing-index canonicalization of an already-started zero-goal
        # combination is not invariant under the target action.  Enumerate
        # that future-z case until a symmetry-compatible combination quotient
        # is supplied.
        if state.remaining_z and state.last_explicit_zero >= 0:
            return tuple((candidate, (candidate,)) for candidate in ordered)
        domain_set = set(ordered)
        stabilizer = word_stabilizer(state.selected)
        bucket, goal = self.choose_domain(state)
        # For full compiler domains, every selected-word stabilizer element
        # preserves the complete active service: the verified action maps goal
        # pins, compiled box cells, selected multiplicities, saturation, and
        # hence each reconstructed filtered domain equivariantly.  Restricting
        # to the chosen one-goal domain is therefore exactly goal fixation;
        # the complete zero-goal bucket is already invariant.
        preserving = tuple(
            element for element in stabilizer
            if bucket == "zero" or element.cell_permutation()[goal] == goal
        )
        _require(preserving,
                 "the identity failed to preserve the bound active work state")
        unseen = set(ordered)
        output = []
        while unseen:
            representative = min(unseen)
            images = {
                element.column_image(representative) for element in preserving
            }
            _require(images <= domain_set,
                     "selected-word stabilizer escaped the bound active domain")
            orbit = tuple(sorted(images))
            _require(orbit and set(orbit) <= unseen,
                     "candidate orbit partition overlaps an earlier orbit")
            unseen.difference_update(orbit)
            output.append((representative, orbit))
        _require(sum(len(orbit) for _, orbit in output) == len(ordered),
                 "candidate orbit sizes do not sum to the active domain")
        return tuple(output)


__all__ = [
    "LIVE_SCHEMA_VERSION",
    "LIVE_STRUCTURAL_RULES",
    "ORDERING_POLICIES",
    "LiveCompletionKernel",
    "LiveRejection",
    "LiveRuleMetrics",
    "LiveSearchConfig",
    "LiveState",
    "LiveTransition",
    "LiveWorkUnit",
    "PartialCellNode",
    "PartialIncidence",
    "ResidualSpanState",
    "TypedCandidateDomain",
    "U3LiveError",
    "build_live_work_unit",
    "live_ordering_service_contract",
    "live_runtime_artifact_bindings",
    "live_runtime_artifact_digest",
    "live_work_unit_from_seed_tuple_record",
    "residual_span_state",
]
