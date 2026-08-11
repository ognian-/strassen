"""Plan-7 ordering tournament and production-viability gate.

Measurements in this module are useful only when policies run on the same
declared pilot cases.  Selection uses orbit-weighted raw coverage per unit of
deterministic search/decoder work, subject to the frozen memory ceiling.  The
viability gate remains false unless full-domain cases from every declared cost
stratum, including the upper tail, complete through the fringe backend.
"""

from __future__ import annotations

from dataclasses import dataclass, replace
from fractions import Fraction
import math
import resource
import sys
import time
from typing import Sequence

from plan7_records import resource_envelope, scientific_domain, target_action_digest
from u3_branch import (
    branch_compiler_digest,
    search_dictionary_digest,
    stable_digest,
)
from u3_live import LiveSearchConfig, LiveWorkUnit, ORDERING_POLICIES
from u3_live_search import LiveSearchOutcome, bounded_live_search


BENCHMARK_SCHEMA_VERSION = 1
REQUIRED_STRUCTURAL_RULES = frozenset({
    "typed-domain-quota-failure",
    "clean-multiplicity-overflow",
    "odd-111-unreachable",
    "typed-junk-capacity",
    "residual-outside-active-span",
    "partial-sign-charged-dependency",
    "junk-unit-domain-empty",
    "junk-unit-force",
    "closure",
    "closed-unpinned-component-observed",
})
VIABILITY_CHECK_NAMES = (
    "matching_and_tuple_census",
    "active_domain_propagation",
    "live_hash_fringe",
    "mode_specific_structural_rules",
    "block26_distractor_vertical_slice",
    "comparable_seven_policy_tournament",
    "all_cost_strata_including_upper_tail",
    "orbit_weighted_resource_projection",
)


class U3BenchmarkError(ValueError):
    """A pilot stratum, tournament, or viability declaration is malformed."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise U3BenchmarkError(message)


def peak_process_rss_bytes() -> int:
    """Return the operating system's process high-water RSS in bytes.

    ``tracemalloc`` sees only Python allocator traffic and therefore cannot be
    compared with the Phase-0 RSS ceiling.  ``ru_maxrss`` is an actual process
    resident-set high-water mark.  Its unit is bytes on macOS and KiB on the
    Linux platforms used for the search.
    """

    value = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    _require(type(value) in (int, float) and value >= 0,
             "the operating system returned a malformed peak RSS")
    scale = 1 if sys.platform == "darwin" else 1024
    return int(value) * scale


def _inclusive_range(value: object, label: str) -> tuple[int, int] | None:
    if value is None:
        return None
    _require(type(value) is tuple and len(value) == 2
             and all(type(item) is int and item >= 0 for item in value)
             and value[0] <= value[1],
             f"{label} must be an inclusive nonnegative integer range")
    return value


@dataclass(frozen=True, slots=True)
class PilotStratification:
    """Dimensions fixed before timing one canonical pilot.

    Ranges allow several concrete tuples to represent the same declared cost
    band.  A production pilot must declare all five Plan-7 dimensions; a
    deliberately reduced integration control may leave rank/sign ranges
    absent and can never satisfy the real-strata gate.
    """

    matching_stabilizer_order: int
    concrete_seed_footprint: int
    active_pool_range: tuple[int, int]
    residual_rank_range: tuple[int, int] | None
    projected_sign_width_range: tuple[int, int] | None

    def __post_init__(self) -> None:
        _require(type(self.matching_stabilizer_order) is int
                 and self.matching_stabilizer_order > 0
                 and 1_296 % self.matching_stabilizer_order == 0,
                 "pilot matching stabilizer must divide 1,296")
        _require(type(self.concrete_seed_footprint) is int
                 and self.concrete_seed_footprint >= 0,
                 "pilot seed footprint must be nonnegative")
        _inclusive_range(self.active_pool_range, "active-pool range")
        _inclusive_range(self.residual_rank_range, "residual-rank range")
        _inclusive_range(
            self.projected_sign_width_range, "projected-sign-width range"
        )

    @property
    def production_complete(self) -> bool:
        return (
            self.residual_rank_range is not None
            and self.projected_sign_width_range is not None
        )

    def to_data(self) -> dict[str, object]:
        return {
            "matching_stabilizer_order": self.matching_stabilizer_order,
            "concrete_seed_footprint": self.concrete_seed_footprint,
            "concrete_seed_footprint_definition": (
                "distinct_junk_cells_touched_by_the_concrete_seed_tuple"
            ),
            "active_pool_range": list(self.active_pool_range),
            "residual_rank_range": (
                None if self.residual_rank_range is None
                else list(self.residual_rank_range)
            ),
            "projected_sign_width_range": (
                None if self.projected_sign_width_range is None
                else list(self.projected_sign_width_range)
            ),
            "production_complete": self.production_complete,
        }


@dataclass(frozen=True, slots=True)
class PilotCase:
    """One predeclared matching/tuple cost-stratum representative."""

    label: str
    cost_stratum: str
    work_unit: LiveWorkUnit
    upper_tail: bool = False
    stratification: PilotStratification | None = None

    def __post_init__(self) -> None:
        _require(type(self.label) is str and self.label
                 and type(self.cost_stratum) is str and self.cost_stratum,
                 "pilot label and cost stratum must be nonempty")
        _require(type(self.work_unit) is LiveWorkUnit
                 and type(self.upper_tail) is bool,
                 "pilot case requires a live work unit and boolean tail flag")
        _require(self.stratification is None
                 or type(self.stratification) is PilotStratification,
                 "pilot stratification must be explicit or absent")
        if self.stratification is not None:
            _require(
                self.stratification.matching_stabilizer_order
                == self.work_unit.matching_stabilizer_order,
                "declared pilot stabilizer differs from its work unit",
            )

    @property
    def raw_orbit_weight(self) -> int:
        _require(self.work_unit.matching_stabilizer_order
                 % self.work_unit.seed_tuple_stabilizer_order == 0,
                 "pilot tuple stabilizer does not divide its matching stabilizer")
        tuple_orbit = (
            self.work_unit.matching_stabilizer_order
            // self.work_unit.seed_tuple_stabilizer_order
        )
        return self.work_unit.matching_orbit_size * tuple_orbit

    @property
    def pilot_key(self) -> str:
        return stable_digest({
            "kind": "u3_plan7_pilot_case",
            "label": self.label,
            "cost_stratum": self.cost_stratum,
            "upper_tail": self.upper_tail,
            "work_unit_key": self.work_unit.work_unit_key,
            "raw_orbit_weight": self.raw_orbit_weight,
            "stratification": (
                None if self.stratification is None
                else self.stratification.to_data()
            ),
        })


@dataclass(frozen=True, slots=True)
class PolicyMeasurement:
    pilot: PilotCase
    policy: str
    outcome: LiveSearchOutcome
    elapsed_seconds: float
    cpu_seconds: float
    peak_rss_bytes: int
    maximum_nodes: int
    concrete_seed_footprint: int
    root_active_pool_size: int
    root_residual_rank: int | None
    root_projected_width: int | None

    @property
    def observed_cost_signature(self) -> tuple[object, ...]:
        return (
            self.pilot.work_unit.matching_stabilizer_order,
            self.concrete_seed_footprint,
            self.root_active_pool_size,
            self.root_residual_rank,
            self.root_projected_width,
        )

    @property
    def matches_declared_stratum(self) -> bool:
        declared = self.pilot.stratification
        if declared is None:
            return False
        rank_range = declared.residual_rank_range
        width_range = declared.projected_sign_width_range
        return (
            declared.matching_stabilizer_order
            == self.pilot.work_unit.matching_stabilizer_order
            and declared.concrete_seed_footprint == self.concrete_seed_footprint
            and declared.active_pool_range[0] <= self.root_active_pool_size
            <= declared.active_pool_range[1]
            and (
                rank_range is None and self.root_residual_rank is None
                or rank_range is not None and self.root_residual_rank is not None
                and rank_range[0] <= self.root_residual_rank <= rank_range[1]
            )
            and (
                width_range is None and self.root_projected_width is None
                or width_range is not None and self.root_projected_width is not None
                and width_range[0] <= self.root_projected_width <= width_range[1]
            )
        )

    @property
    def deterministic_work(self) -> int:
        return max(1, (
            self.outcome.nodes_visited
            + sum(item.decoder.build_entries_visited
                  + item.decoder.probe_locations_visited
                  for item in self.outcome.fringe_outcomes)
        ))

    @property
    def completed_raw_coverage(self) -> int:
        return self.pilot.raw_orbit_weight if self.outcome.completed_work_unit else 0

    def to_data(self) -> dict[str, object]:
        return {
            "schema_version": BENCHMARK_SCHEMA_VERSION,
            "kind": "u3_plan7_policy_measurement",
            "pilot_key": self.pilot.pilot_key,
            "pilot_label": self.pilot.label,
            "cost_stratum": self.pilot.cost_stratum,
            "upper_tail": self.pilot.upper_tail,
            "full_compiled_domains": self.pilot.work_unit.full_compiled_domains,
            "declared_stratification": (
                None if self.pilot.stratification is None
                else self.pilot.stratification.to_data()
            ),
            "matches_declared_stratum": self.matches_declared_stratum,
            "policy": self.policy,
            "elapsed_seconds": self.elapsed_seconds,
            "cpu_seconds": self.cpu_seconds,
            "peak_rss_bytes": self.peak_rss_bytes,
            "rss_scope": "process_high_water_mark_at_work_unit_completion",
            "maximum_nodes": self.maximum_nodes,
            "deterministic_work": self.deterministic_work,
            "raw_orbit_weight": self.pilot.raw_orbit_weight,
            "completed_raw_coverage": self.completed_raw_coverage,
            "matching_stabilizer_order": (
                self.pilot.work_unit.matching_stabilizer_order
            ),
            "concrete_seed_footprint": self.concrete_seed_footprint,
            "root_active_pool_size": self.root_active_pool_size,
            "root_residual_rank": self.root_residual_rank,
            "root_projected_width": self.root_projected_width,
            "outcome": self.outcome.to_data(),
        }


@dataclass(frozen=True, slots=True)
class PolicyScore:
    policy: str
    pilot_keys: tuple[str, ...]
    completed_pilots: int
    completed_raw_coverage: int
    deterministic_work: int
    throughput: Fraction
    elapsed_seconds: float
    cpu_seconds: float
    peak_rss_bytes: int
    maximum_work_unit_seconds: float
    hits: int

    def to_data(self) -> dict[str, object]:
        return {
            "policy": self.policy,
            "pilot_keys": list(self.pilot_keys),
            "completed_pilots": self.completed_pilots,
            "completed_raw_coverage": self.completed_raw_coverage,
            "deterministic_work": self.deterministic_work,
            "raw_coverage_per_unit_work": {
                "numerator": self.throughput.numerator,
                "denominator": self.throughput.denominator,
            },
            "elapsed_seconds": self.elapsed_seconds,
            "cpu_seconds": self.cpu_seconds,
            "peak_rss_bytes": self.peak_rss_bytes,
            "maximum_work_unit_seconds": self.maximum_work_unit_seconds,
            "hits": self.hits,
        }


@dataclass(frozen=True, slots=True)
class OrderingTournament:
    measurements: tuple[PolicyMeasurement, ...]
    scores: tuple[PolicyScore, ...]
    selected_policy: str | None
    memory_limit_bytes: int
    comparable_pilot_keys: tuple[str, ...]

    @property
    def all_required_policies_measured(self) -> bool:
        required = set(ORDERING_POLICIES)
        score_policies = tuple(score.policy for score in self.scores)
        measurement_pairs = tuple(
            (item.policy, item.pilot.pilot_key) for item in self.measurements
        )
        expected_pairs = {
            (policy, pilot_key)
            for policy in ORDERING_POLICIES
            for pilot_key in self.comparable_pilot_keys
        }
        return (
            len(score_policies) == len(required)
            and len(set(score_policies)) == len(score_policies)
            and set(score_policies) == required
            and len(measurement_pairs) == len(expected_pairs)
            and set(measurement_pairs) == expected_pairs
        )

    @property
    def dimensions_comparable(self) -> bool:
        by_pilot: dict[str, set[tuple[object, ...]]] = {}
        bounds_by_pilot: dict[str, set[int]] = {}
        measurement_pairs = []
        for measurement in self.measurements:
            key = measurement.pilot.pilot_key
            measurement_pairs.append((measurement.policy, key))
            by_pilot.setdefault(key, set()).add(
                measurement.observed_cost_signature
            )
            bounds_by_pilot.setdefault(key, set()).add(measurement.maximum_nodes)
        score_policies = tuple(score.policy for score in self.scores)
        expected_pairs = {
            (policy, pilot_key)
            for policy in score_policies
            for pilot_key in self.comparable_pilot_keys
        }
        return (
            len(score_policies) == len(set(score_policies))
            and tuple(sorted(by_pilot)) == self.comparable_pilot_keys
            and len(measurement_pairs) == len(expected_pairs)
            and set(measurement_pairs) == expected_pairs
            and all(len(values) == 1 for values in by_pilot.values())
            and all(len(values) == 1 for values in bounds_by_pilot.values())
            and all(score.pilot_keys == self.comparable_pilot_keys
                    for score in self.scores)
        )

    @property
    def production_pilot_scope_complete(self) -> bool:
        return bool(self.measurements) and all(
            item.pilot.work_unit.full_compiled_domains
            and (
                item.pilot.work_unit.branch.weight,
                item.pilot.work_unit.branch.q_goal,
                item.pilot.work_unit.branch.z,
                item.pilot.work_unit.branch.u,
                item.pilot.work_unit.branch.s,
                item.pilot.work_unit.branch.mode,
            ) == (23, 0, 0, 19, 4, "clean-signable")
            and item.pilot.stratification is not None
            and item.pilot.stratification.production_complete
            and item.matches_declared_stratum
            for item in self.measurements
        )

    @property
    def selected_configuration_digest(self) -> str | None:
        digests = {
            item.outcome.configuration.digest
            for item in self.measurements
            if item.policy == self.selected_policy
        }
        _require(len(digests) <= 1,
                 "selected policy was measured under different configurations")
        return None if not digests else next(iter(digests))

    @property
    def production_compiler_digest(self) -> str | None:
        """Freeze the winner only after the complete seven-policy tournament."""

        if (
            self.selected_policy is None
            or not self.all_required_policies_measured
            or not self.dimensions_comparable
            or not self.production_pilot_scope_complete
        ):
            return None
        return stable_digest({
            "kind": "u3_plan7_production_search_compiler",
            "schema_version": BENCHMARK_SCHEMA_VERSION,
            "dictionary_sha256": search_dictionary_digest(),
            "branch_compiler_sha256": branch_compiler_digest(),
            "target_action_sha256": target_action_digest(),
            "authorized_branch": {
                "weight": 23,
                "q_goal": 0,
                "z": 0,
                "u": 19,
                "s": 4,
                "mode": "clean-signable",
            },
            "selected_policy": self.selected_policy,
            "selected_configuration_sha256": self.selected_configuration_digest,
            "policy_tie_breaks": (
                "policy_score_then_dictionary_index_as_encoded_by_configuration"
            ),
        })

    @property
    def tournament_digest(self) -> str:
        # This record digest binds the empirical measurements used by the
        # resource gate.  It is intentionally separate from the production
        # compiler digest, which freezes only the selected policy/configuration.
        return stable_digest({
            "kind": "u3_plan7_ordering_tournament",
            "measurements": [{
                "pilot_key": item.pilot.pilot_key,
                "policy": item.policy,
                "completed": item.outcome.completed_work_unit,
                "deterministic_work": item.deterministic_work,
                "completed_raw_coverage": item.completed_raw_coverage,
                "elapsed_seconds": item.elapsed_seconds,
                "cpu_seconds": item.cpu_seconds,
                "peak_rss_bytes": item.peak_rss_bytes,
                "maximum_nodes": item.maximum_nodes,
                "observed_cost_signature": list(item.observed_cost_signature),
                "outcome_sha256": stable_digest(item.outcome.to_data()),
            } for item in self.measurements],
            "scores": [{
                "policy": score.policy,
                "pilot_keys": list(score.pilot_keys),
                "coverage": score.completed_raw_coverage,
                "work": score.deterministic_work,
                "elapsed_seconds": score.elapsed_seconds,
                "cpu_seconds": score.cpu_seconds,
                "peak_rss_bytes": score.peak_rss_bytes,
                "maximum_work_unit_seconds": score.maximum_work_unit_seconds,
            } for score in self.scores],
            "selected_policy": self.selected_policy,
            "memory_limit_bytes": self.memory_limit_bytes,
            "selection_metric": "orbit_weighted_raw_coverage_per_deterministic_work",
            "tie_break": "lexicographically_smallest_policy",
            "all_required_policies_measured": self.all_required_policies_measured,
            "dimensions_comparable": self.dimensions_comparable,
            "production_pilot_scope_complete": (
                self.production_pilot_scope_complete
            ),
        })

    def to_data(self) -> dict[str, object]:
        return {
            "schema_version": BENCHMARK_SCHEMA_VERSION,
            "kind": "u3_plan7_ordering_tournament",
            "measurements": [item.to_data() for item in self.measurements],
            "scores": [item.to_data() for item in self.scores],
            "selected_policy": self.selected_policy,
            "selected_configuration_sha256": self.selected_configuration_digest,
            "production_compiler_sha256": self.production_compiler_digest,
            "memory_limit_bytes": self.memory_limit_bytes,
            "comparable_pilot_keys": list(self.comparable_pilot_keys),
            "all_required_policies": list(ORDERING_POLICIES),
            "all_required_policies_measured": self.all_required_policies_measured,
            "dimensions_comparable": self.dimensions_comparable,
            "production_pilot_scope_complete": (
                self.production_pilot_scope_complete
            ),
            "selection_metric": "orbit_weighted_raw_coverage_per_deterministic_work",
            "tie_break": "lexicographically_smallest_policy",
            "tournament_sha256": self.tournament_digest,
        }


def _measure(
    pilot: PilotCase,
    configuration: LiveSearchConfig,
    *,
    max_nodes: int,
) -> PolicyMeasurement:
    _, root, seed_footprint, active_pool, rank, width = _root_cost_dimensions(
        pilot.work_unit, configuration
    )
    started = time.perf_counter()
    started_cpu = time.process_time()
    outcome = bounded_live_search(
        pilot.work_unit, configuration, max_nodes=max_nodes, max_hits=0
    )
    elapsed = time.perf_counter() - started
    cpu = time.process_time() - started_cpu
    peak_rss = peak_process_rss_bytes()
    measurement = PolicyMeasurement(
        pilot, configuration.ordering_policy, outcome, elapsed, cpu, peak_rss,
        max_nodes, seed_footprint, active_pool, rank, width,
    )
    if pilot.stratification is not None:
        _require(measurement.matches_declared_stratum,
                 "pilot root escaped its predeclared cost stratum")
    return measurement


def _root_cost_dimensions(
    work_unit: LiveWorkUnit,
    configuration: LiveSearchConfig,
) -> tuple[object, object, int, int, int | None, int | None]:
    """Measure the declared cost axes even when optional cuts are disabled."""

    from u3_live import LiveCompletionKernel, residual_span_state
    from u3_partial_sign import build_projected_sign_state, term_from_column_record

    kernel = LiveCompletionKernel(work_unit, configuration)
    root = kernel.root()
    seed_footprint = len({
        cell for index in work_unit.seed_indices
        for cell in kernel.records[index].junk_cells
    })
    if root.state is None:
        return kernel, root, seed_footprint, 0, None, None
    state = root.state
    active = tuple(sorted({
        candidate for domain in state.one_goal_domains
        for candidate in domain.candidates
    } | set(state.zero_goal_candidates)))
    span = residual_span_state(
        tuple(kernel.records[index].expansion_mask for index in active),
        state.residual,
    )
    terms = tuple(
        term_from_column_record(kernel.records[index]) for index in state.selected
    )
    projected = build_projected_sign_state(
        terms,
        kernel.goal_cells,
        state.closed_cells,
        active_domain_digest=state.active_domain_digest,
        branch_digest=stable_digest(work_unit.branch.to_data()),
    )
    return (
        kernel,
        root,
        seed_footprint,
        len(active),
        span.rank,
        projected.retained_variable_count,
    )


def predeclare_pilot_stratification(
    work_unit: LiveWorkUnit,
    configuration: LiveSearchConfig,
) -> PilotStratification:
    """Freeze exact root dimensions before timing/order-policy comparison."""

    _require(type(work_unit) is LiveWorkUnit
             and type(configuration) is LiveSearchConfig
             and work_unit.branch.mode == configuration.mode,
             "pilot stratification requires a matching work unit/configuration")
    _, root, seed_footprint, active_pool, rank, width = _root_cost_dimensions(
        work_unit, configuration
    )
    _require(root.state is not None,
             "a root-rejected work unit cannot define a completed pilot stratum")
    _require(rank is not None and width is not None,
             "pilot cost dimensions were not computed")
    return PilotStratification(
        work_unit.matching_stabilizer_order,
        seed_footprint,
        (active_pool, active_pool),
        (rank, rank),
        (width, width),
    )


def run_ordering_tournament(
    pilots: Sequence[PilotCase],
    policies: Sequence[str],
    *,
    base_configuration: LiveSearchConfig,
    max_nodes: int = 10_000,
    memory_limit_bytes: int | None = None,
) -> OrderingTournament:
    """Compare policies on exactly the same declared pilot work units."""

    cases = tuple(pilots)
    policy_names = tuple(policies)
    _require(cases
             and len({case.pilot_key for case in cases}) == len(cases)
             and len({case.work_unit.work_unit_key for case in cases}) == len(cases),
             "ordering tournament pilots/work units must be nonempty and distinct")
    _require(len(policy_names) >= 2
             and policy_names == tuple(dict.fromkeys(policy_names))
             and all(policy in ORDERING_POLICIES for policy in policy_names),
             "ordering tournament requires at least two distinct known policies")
    _require(all(case.work_unit.branch.mode == base_configuration.mode
                 for case in cases),
             "pilot modes differ from the base search configuration")
    envelope = resource_envelope()
    memory_limit = (
        int(envelope["maximum_peak_rss_bytes_per_worker"])
        if memory_limit_bytes is None else memory_limit_bytes
    )
    _require(type(memory_limit) is int and memory_limit > 0,
             "ordering tournament memory limit must be positive")
    measurements = tuple(
        _measure(
            case,
            replace(base_configuration, ordering_policy=policy),
            max_nodes=max_nodes,
        )
        for policy in policy_names for case in cases
    )
    expected_keys = tuple(sorted(case.pilot_key for case in cases))
    scores = []
    for policy in policy_names:
        selected = tuple(item for item in measurements if item.policy == policy)
        keys = tuple(sorted(item.pilot.pilot_key for item in selected))
        _require(keys == expected_keys,
                 "two policies were not measured on the same pilot set")
        work = sum(item.deterministic_work for item in selected)
        coverage = sum(item.completed_raw_coverage for item in selected)
        scores.append(PolicyScore(
            policy,
            keys,
            sum(item.outcome.completed_work_unit for item in selected),
            coverage,
            work,
            Fraction(coverage, work),
            sum(item.elapsed_seconds for item in selected),
            sum(item.cpu_seconds for item in selected),
            max(item.peak_rss_bytes for item in selected),
            max(item.elapsed_seconds for item in selected),
            sum(len(item.outcome.hits) for item in selected),
        ))
    eligible = [
        score for score in scores
        if score.peak_rss_bytes <= memory_limit
        and score.completed_raw_coverage > 0
    ]
    selected_policy = None
    if eligible:
        selected_policy = min(
            eligible,
            key=lambda score: (-score.throughput, score.policy),
        ).policy
    return OrderingTournament(
        measurements,
        tuple(scores),
        selected_policy,
        memory_limit,
        expected_keys,
    )


@dataclass(frozen=True, slots=True)
class ViabilityEvidence:
    """Predeclared non-performance facts required by the production gate."""

    matching_manifest_exhausted: bool
    tuple_stabilizers_verified: bool
    propagation_bruteforce_verified: bool
    clean_complete_mode_audited: bool
    structural_rules_fired: tuple[str, ...]
    block26_vertical_slice_passed: bool
    declared_cost_strata: tuple[str, ...]
    estimated_persistent_bytes: int | None = None
    validated_parallel_workers: int = 1
    gf2_complete_mode_audited: bool = False

    def __post_init__(self) -> None:
        _require(all(type(value) is bool for value in (
            self.matching_manifest_exhausted,
            self.tuple_stabilizers_verified,
            self.propagation_bruteforce_verified,
            self.clean_complete_mode_audited,
            self.block26_vertical_slice_passed,
            self.gf2_complete_mode_audited,
        )), "viability evidence flags must be booleans")
        _require(all(type(rule) is str and rule
                     for rule in self.structural_rules_fired)
                 and self.structural_rules_fired
                 == tuple(sorted(set(self.structural_rules_fired))),
                 "fired structural rules must be sorted and distinct")
        _require(all(type(stratum) is str and stratum
                     for stratum in self.declared_cost_strata)
                 and self.declared_cost_strata
                 == tuple(sorted(set(self.declared_cost_strata)))
                 and self.declared_cost_strata,
                 "declared cost strata must be a nonempty canonical tuple")
        _require(self.estimated_persistent_bytes is None or (
                     type(self.estimated_persistent_bytes) is int
                     and self.estimated_persistent_bytes >= 0
                 ), "persistent-byte estimate must be absent or nonnegative")
        worker_limit = int(resource_envelope()["maximum_parallel_workers"])
        _require(type(self.validated_parallel_workers) is int
                 and 1 <= self.validated_parallel_workers <= worker_limit,
                 "validated parallel workers exceed the frozen envelope")

    @property
    def evidence_digest(self) -> str:
        return stable_digest(self.to_data(include_digest=False))

    def to_data(self, *, include_digest: bool = True) -> dict[str, object]:
        data: dict[str, object] = {
            "schema_version": BENCHMARK_SCHEMA_VERSION,
            "kind": "u3_plan7_production_viability_evidence",
            "matching_manifest_exhausted": self.matching_manifest_exhausted,
            "tuple_stabilizers_verified": self.tuple_stabilizers_verified,
            "propagation_bruteforce_verified": (
                self.propagation_bruteforce_verified
            ),
            "clean_complete_mode_audited": self.clean_complete_mode_audited,
            "gf2_complete_mode_audited": self.gf2_complete_mode_audited,
            "structural_rules_fired": list(self.structural_rules_fired),
            "block26_vertical_slice_passed": self.block26_vertical_slice_passed,
            "declared_cost_strata": list(self.declared_cost_strata),
            "estimated_persistent_bytes": self.estimated_persistent_bytes,
            "validated_parallel_workers": self.validated_parallel_workers,
        }
        if include_digest:
            data["evidence_sha256"] = self.evidence_digest
        return data


@dataclass(frozen=True, slots=True)
class ProductionViability:
    checks: tuple[tuple[str, bool], ...]
    production_authorized: bool
    selected_policy: str | None
    projected_cpu_seconds: float | None
    projected_wall_seconds: float | None
    projected_peak_rss_bytes_per_worker: int | None
    selected_configuration_digest: str | None
    production_compiler_digest: str | None
    estimated_persistent_bytes: int | None
    validated_parallel_workers: int
    tournament_digest: str
    evidence_digest: str
    resource_envelope_id: str
    scientific_domain_id: str
    reason: str

    def __post_init__(self) -> None:
        _require(tuple(key for key, _ in self.checks) == VIABILITY_CHECK_NAMES
                 and all(type(value) is bool for _, value in self.checks),
                 "production viability must contain the eight canonical checks")
        _require(type(self.production_authorized) is bool
                 and self.production_authorized
                 == all(value for _, value in self.checks),
                 "production authorization disagrees with its checks")
        _require(self.selected_policy is None
                 or self.selected_policy in ORDERING_POLICIES,
                 "viability selected an unknown policy")
        _require(all(value is None or (
                         type(value) in (int, float)
                         and math.isfinite(value) and value >= 0
                     )
                     for value in (
                         self.projected_cpu_seconds,
                         self.projected_wall_seconds,
                         self.projected_peak_rss_bytes_per_worker,
                     )), "viability resource projections are malformed")
        for value, label in (
            (self.selected_configuration_digest, "selected configuration"),
            (self.production_compiler_digest, "production compiler"),
        ):
            _require(value is None or (
                type(value) is str and len(value) == 64
                and all(character in "0123456789abcdef" for character in value)
            ), f"{label} digest is malformed")
        for value, label in (
            (self.tournament_digest, "ordering tournament"),
            (self.evidence_digest, "viability evidence"),
            (self.resource_envelope_id, "resource envelope"),
            (self.scientific_domain_id, "scientific domain"),
        ):
            _require(type(value) is str and len(value) == 64
                     and all(character in "0123456789abcdef"
                             for character in value),
                     f"{label} digest is malformed")
        _require(self.resource_envelope_id
                 == str(resource_envelope()["envelope_id"])
                 and self.scientific_domain_id
                 == str(scientific_domain()["domain_id"]),
                 "viability resource/scientific-domain bindings have drifted")
        _require(self.estimated_persistent_bytes is None or (
                     type(self.estimated_persistent_bytes) is int
                     and self.estimated_persistent_bytes >= 0
                 ),
                 "viability persistent-byte estimate is malformed")
        envelope = resource_envelope()
        _require(type(self.validated_parallel_workers) is int
                 and 1 <= self.validated_parallel_workers
                 <= int(envelope["maximum_parallel_workers"]),
                 "viability parallel-worker count is malformed")
        if self.production_authorized:
            _require(self.selected_policy is not None
                     and self.selected_configuration_digest is not None
                     and self.production_compiler_digest is not None
                     and self.projected_cpu_seconds is not None
                     and self.projected_wall_seconds is not None
                     and self.projected_peak_rss_bytes_per_worker is not None,
                     "an authorized production record is incomplete")
            _require(self.estimated_persistent_bytes is not None,
                     "authorized production omitted persistent storage accounting")
        _require(type(self.reason) is str and self.reason,
                 "viability reason must be nonempty")

    @property
    def authorization_digest(self) -> str | None:
        if not self.production_authorized:
            return None
        return stable_digest({
            "kind": "u3_plan7_production_authorization",
            "schema_version": BENCHMARK_SCHEMA_VERSION,
            "checks": [[key, value] for key, value in self.checks],
            "selected_policy": self.selected_policy,
            "production_compiler_sha256": self.production_compiler_digest,
            "selected_configuration_sha256": self.selected_configuration_digest,
            "resource_envelope_id": self.resource_envelope_id,
            "estimated_persistent_bytes": self.estimated_persistent_bytes,
            "validated_parallel_workers": self.validated_parallel_workers,
            "tournament_sha256": self.tournament_digest,
            "evidence_sha256": self.evidence_digest,
            "scientific_domain_id": self.scientific_domain_id,
            "projected_cpu_seconds": self.projected_cpu_seconds,
            "projected_wall_seconds": self.projected_wall_seconds,
            "projected_peak_rss_bytes_per_worker": (
                self.projected_peak_rss_bytes_per_worker
            ),
            "resource_projection_method": (
                "maximum_observed_cpu_and_wall_seconds_per_raw_orbit_member_"
                "across_completed_declared_strata"
            ),
        })

    def to_data(self) -> dict[str, object]:
        return {
            "schema_version": BENCHMARK_SCHEMA_VERSION,
            "kind": "u3_plan7_production_viability_gate",
            "checks": {key: value for key, value in self.checks},
            "production_authorized": self.production_authorized,
            "selected_policy": self.selected_policy,
            "projected_cpu_seconds": self.projected_cpu_seconds,
            "projected_wall_seconds": self.projected_wall_seconds,
            "projected_peak_rss_bytes_per_worker": (
                self.projected_peak_rss_bytes_per_worker
            ),
            "production_compiler_sha256": self.production_compiler_digest,
            "selected_configuration_sha256": self.selected_configuration_digest,
            "resource_envelope_id": self.resource_envelope_id,
            "estimated_persistent_bytes": self.estimated_persistent_bytes,
            "validated_parallel_workers": self.validated_parallel_workers,
            "tournament_sha256": self.tournament_digest,
            "evidence_sha256": self.evidence_digest,
            "scientific_domain_id": self.scientific_domain_id,
            "production_authorization_sha256": self.authorization_digest,
            "resource_projection_method": (
                "maximum_observed_cpu_and_wall_seconds_per_raw_orbit_member_"
                "across_completed_declared_strata"
            ),
            "reason": self.reason,
            "response_when_false": (
                "strengthen or replace the backend; do not enlarge an arbitrary "
                "DFS prefix"
            ),
        }


def evaluate_production_viability(
    tournament: OrderingTournament,
    evidence: ViabilityEvidence,
) -> ProductionViability:
    """Apply all eight Plan-7 production gates without optimistic defaults."""

    selected_score = next(
        (score for score in tournament.scores
         if score.policy == tournament.selected_policy),
        None,
    )
    selected_measurements = tuple(
        item for item in tournament.measurements
        if item.policy == tournament.selected_policy
    )
    matching = (evidence.matching_manifest_exhausted
                and evidence.tuple_stabilizers_verified)
    propagation = evidence.propagation_bruteforce_verified
    fringe = bool(selected_measurements) and all(
        item.outcome.fringe_outcomes
        and all(fringe.decoder.completed_full_pool
                for fringe in item.outcome.fringe_outcomes)
        for item in selected_measurements
    )
    rules = (REQUIRED_STRUCTURAL_RULES
             <= set(evidence.structural_rules_fired)
             and evidence.clean_complete_mode_audited
             and evidence.gf2_complete_mode_audited)
    block = evidence.block26_vertical_slice_passed
    comparable = (len(tournament.scores) >= 2
                  and tournament.all_required_policies_measured
                  and tournament.dimensions_comparable
                  and all(score.pilot_keys == tournament.comparable_pilot_keys
                          for score in tournament.scores))
    completed_strata = {
        item.pilot.cost_stratum for item in selected_measurements
        if item.pilot.work_unit.full_compiled_domains
        and item.pilot.stratification is not None
        and item.pilot.stratification.production_complete
        and item.matches_declared_stratum
        and item.outcome.root_rejection is None
        and item.outcome.completed_work_unit
    }
    strata = set(evidence.declared_cost_strata) <= completed_strata
    upper_tail = any(
        item.pilot.upper_tail and item.pilot.work_unit.full_compiled_domains
        and item.pilot.stratification is not None
        and item.pilot.stratification.production_complete
        and item.matches_declared_stratum
        and item.outcome.completed_work_unit
        for item in selected_measurements
    )
    all_selected_pilots_completed = bool(selected_measurements) and all(
        item.pilot.work_unit.full_compiled_domains
        and item.pilot.stratification is not None
        and item.pilot.stratification.production_complete
        and item.matches_declared_stratum
        and item.outcome.root_rejection is None
        and item.outcome.completed_work_unit
        for item in selected_measurements
    )
    all_strata = (
        tournament.production_pilot_scope_complete
        and strata
        and upper_tail
        and all_selected_pilots_completed
    )

    projected_cpu = projected_wall = None
    projected_rss = None
    resource_ok = False
    if (
        all_strata
        and tournament.production_compiler_digest is not None
        and selected_score is not None
        and selected_score.completed_raw_coverage > 0
    ):
        significant = int(scientific_domain()["raw_concrete_four_seed_tuple_count"])
        cpu_seconds_per_raw = max(
            item.cpu_seconds / item.completed_raw_coverage
            for item in selected_measurements
            if item.completed_raw_coverage > 0
        )
        wall_seconds_per_raw = max(
            item.elapsed_seconds / item.completed_raw_coverage
            for item in selected_measurements
            if item.completed_raw_coverage > 0
        )
        projected_cpu = cpu_seconds_per_raw * significant
        envelope = resource_envelope()
        workers = evidence.validated_parallel_workers
        projected_wall = wall_seconds_per_raw * significant / workers
        projected_rss = selected_score.peak_rss_bytes
        resource_ok = (
            selected_score.peak_rss_bytes
            <= int(envelope["maximum_peak_rss_bytes_per_worker"])
            and evidence.estimated_persistent_bytes is not None
            and evidence.estimated_persistent_bytes
            <= int(envelope["maximum_persistent_bytes"])
            and selected_score.maximum_work_unit_seconds
            <= int(envelope["maximum_atomic_work_unit_seconds"])
            and projected_cpu
            <= int(envelope["maximum_aggregate_cpu_hours"]) * 3600
            and projected_wall <= int(envelope["maximum_wall_clock_seconds"])
        )
    checks = (
        ("matching_and_tuple_census", matching),
        ("active_domain_propagation", propagation),
        ("live_hash_fringe", fringe),
        ("mode_specific_structural_rules", rules),
        ("block26_distractor_vertical_slice", block),
        ("comparable_seven_policy_tournament", comparable),
        ("all_cost_strata_including_upper_tail", all_strata),
        ("orbit_weighted_resource_projection", resource_ok),
    )
    authorized = all(value for _, value in checks)
    failed = tuple(key for key, value in checks if not value)
    reason = (
        "all Plan-7 production viability checks passed"
        if authorized else
        "production withheld; failed checks: " + ", ".join(failed)
    )
    return ProductionViability(
        checks, authorized, tournament.selected_policy,
        projected_cpu, projected_wall, projected_rss,
        tournament.selected_configuration_digest,
        tournament.production_compiler_digest,
        evidence.estimated_persistent_bytes,
        evidence.validated_parallel_workers,
        tournament.tournament_digest,
        evidence.evidence_digest,
        str(resource_envelope()["envelope_id"]),
        str(scientific_domain()["domain_id"]),
        reason,
    )


__all__ = [
    "BENCHMARK_SCHEMA_VERSION",
    "ORDERING_POLICIES",
    "OrderingTournament",
    "PilotCase",
    "PilotStratification",
    "PolicyMeasurement",
    "PolicyScore",
    "ProductionViability",
    "REQUIRED_STRUCTURAL_RULES",
    "U3BenchmarkError",
    "VIABILITY_CHECK_NAMES",
    "ViabilityEvidence",
    "evaluate_production_viability",
    "peak_process_rss_bytes",
    "predeclare_pilot_stratification",
    "run_ordering_tournament",
]
