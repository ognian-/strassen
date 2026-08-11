"""Small end-to-end controls shared by Plan-7 CLI/tests/benchmarks."""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass

from plan6_fixtures import (
    block26_u3_fixture,
    glued_rectangles_fixture,
    naive_u3_fixture,
)
from signed_incidence import local_cost_table, local_flatness
from u3_branch import BranchSpec
from u3_compiler import compile_columns, raw_dictionary
from u3_live import (
    LIVE_STRUCTURAL_RULES,
    LiveCompletionKernel,
    LiveSearchConfig,
    build_live_work_unit,
)
from u3_live_search import LiveSearchOutcome, bounded_live_search
from u3_partial_sign import (
    LocalSignState,
    PartialSignTerm,
    build_projected_sign_state,
    rebuild_and_verify_partial_dependency,
)
from u3_symmetry import goal_cells


DISTRACTOR_COLUMNS = ((718, 16_530), (728, 16_576))


def block26_distractor_work_unit(mode: str = "clean-signable"):
    """Return the deterministic force/closure/decoder vertical-slice root."""

    fixture = block26_u3_fixture()
    records = compile_columns()
    seeds = tuple(index for index in fixture.indices
                  if records[index].goal_bucket == 2)
    domains = {
        records[index].goal_pins[0]: (index,)
        for index in fixture.indices if records[index].goal_bucket == 1
    }
    for goal, distractor in DISTRACTOR_COLUMNS:
        if goal not in domains:
            raise RuntimeError("block-26 distractor goal changed")
        record = records[distractor]
        if record.goal_pins != (goal,):
            raise RuntimeError("block-26 distractor pin changed")
        domains[goal] = tuple(sorted((*domains[goal], distractor)))
    branch = BranchSpec(26, 0, 25, 1, 0, mode)
    return fixture, build_live_work_unit(
        branch,
        seeds,
        one_goal_overrides=domains,
        zero_goal_override=(),
        require_canonical_root=False,
        source_key="block26-distractor-bearing-vertical-slice",
    )


def run_block26_vertical_slice(
    mode: str = "clean-signable",
) -> LiveSearchOutcome:
    fixture, work_unit = block26_distractor_work_unit(mode)
    config = LiveSearchConfig(
        mode=mode,
        ordering_policy="smallest-domain-first",
        span_activation_remaining=2,
        enable_partial_sign=(mode != "gf2-complete"),
        enable_local_energy=(mode != "gf2-complete"),
    )
    outcome = bounded_live_search(
        work_unit, config, max_nodes=100, max_hits=0
    )
    supports = tuple(tuple(gate.record["indices"]) for gate in outcome.hits)
    if supports != (fixture.indices,):
        raise RuntimeError("block-26 vertical slice changed its unique gated hit")
    return outcome


def naive27_live_work_unit(mode: str = "clean-signable"):
    """Return the positive naive-27 fixture through typed live domains."""

    fixture = naive_u3_fixture()
    records = compile_columns()
    domains = {
        records[index].goal_pins[0]: (index,) for index in fixture.indices
    }
    return fixture, build_live_work_unit(
        BranchSpec(27, 0, 27, 0, 0, mode),
        (),
        one_goal_overrides=domains,
        zero_goal_override=(),
        require_canonical_root=False,
        source_key="naive27-positive-live-vertical-slice",
    )


def run_naive27_vertical_slice(
    mode: str = "clean-signable",
) -> LiveSearchOutcome:
    """Traverse naive-27 through structural search, fringe, and exact gate."""

    fixture, work_unit = naive27_live_work_unit(mode)
    outcome = bounded_live_search(
        work_unit,
        LiveSearchConfig(
            mode=mode,
            ordering_policy="smallest-domain-first",
            span_activation_remaining=2,
            enable_partial_sign=(mode != "gf2-complete"),
            enable_local_energy=(mode != "gf2-complete"),
        ),
        max_nodes=100,
        max_hits=0,
    )
    supports = tuple(tuple(gate.record["indices"]) for gate in outcome.hits)
    if supports != (fixture.indices,):
        raise RuntimeError("naive-27 vertical slice changed its unique gated hit")
    return outcome


@dataclass(frozen=True, slots=True)
class MatchedModeAudit:
    clean_signable: LiveSearchOutcome
    clean_complete: LiveSearchOutcome
    identical_supports: bool
    signable_prunes: int
    clean_complete_sign_prunes: int

    @property
    def accepted(self) -> bool:
        return (
            self.identical_supports
            and self.clean_complete_sign_prunes == 0
            and self.clean_signable.completed_work_unit
            and self.clean_complete.completed_work_unit
        )

    def to_data(self) -> dict[str, object]:
        return {
            "schema_version": 1,
            "kind": "u3_plan7_matched_mode_vertical_slice_audit",
            "clean_signable": self.clean_signable.to_data(),
            "clean_complete": self.clean_complete.to_data(),
            "identical_supports": self.identical_supports,
            "signable_prunes": self.signable_prunes,
            "clean_complete_sign_prunes": self.clean_complete_sign_prunes,
            "accepted": self.accepted,
            "scope": "restricted block-26 distractor control only",
        }


def run_matched_mode_audit() -> MatchedModeAudit:
    signable = run_block26_vertical_slice("clean-signable")
    complete = run_block26_vertical_slice("clean-complete")
    signable_supports = tuple(tuple(gate.record["indices"])
                              for gate in signable.hits)
    complete_supports = tuple(tuple(gate.record["indices"])
                              for gate in complete.hits)
    return MatchedModeAudit(
        signable,
        complete,
        signable_supports == complete_supports,
        dict(signable.pruning_counts).get("partial-sign-charged-dependency", 0),
        dict(complete.pruning_counts).get("partial-sign-charged-dependency", 0),
    )


@dataclass(frozen=True, slots=True)
class StructuralRuleControlSummary:
    """Compact outcome of the targeted Phase-3 rule controls."""

    exercised_rules: tuple[str, ...]
    propagation_bruteforce_verified: bool
    closure_bruteforce_verified: bool
    gf2_mode_scope_verified: bool
    partial_dependency_replayed: bool
    component_telemetry_verified: bool
    rule_telemetry_verified: bool

    @property
    def accepted(self) -> bool:
        return (
            set(LIVE_STRUCTURAL_RULES) <= set(self.exercised_rules)
            and self.propagation_bruteforce_verified
            and self.closure_bruteforce_verified
            and self.gf2_mode_scope_verified
            and self.partial_dependency_replayed
            and self.component_telemetry_verified
            and self.rule_telemetry_verified
        )

    def to_data(self) -> dict[str, object]:
        return {
            "schema_version": 1,
            "kind": "u3_plan7_structural_rule_control_summary",
            "exercised_rules": list(self.exercised_rules),
            "propagation_bruteforce_verified": (
                self.propagation_bruteforce_verified
            ),
            "closure_bruteforce_verified": self.closure_bruteforce_verified,
            "gf2_mode_scope_verified": self.gf2_mode_scope_verified,
            "partial_dependency_replayed": self.partial_dependency_replayed,
            "partial_dependency_scope": (
                "glued-rectangle negative through the exact projection/rebuild "
                "service called by the live kernel"
            ),
            "component_telemetry_verified": self.component_telemetry_verified,
            "rule_telemetry_verified": self.rule_telemetry_verified,
            "accepted": self.accepted,
        }


def _cheap_live_config(mode: str, **changes: object) -> LiveSearchConfig:
    values: dict[str, object] = {
        "mode": mode,
        "enable_odd_111": False,
        "enable_typed_capacity": False,
        "enable_residual_span": False,
        "enable_partial_sign": False,
        "enable_local_energy": False,
    }
    values.update(changes)
    return LiveSearchConfig(**values)


def _brute_block26_fixed_point(work_unit: object) -> tuple[
    tuple[int, ...], tuple[int, ...], tuple[tuple[int, tuple[int, ...]], ...],
    tuple[int, ...],
]:
    """Independent finite-set oracle for the restricted root propagation."""

    records = compile_columns()
    goal_mask = raw_dictionary()[2]
    selected = set(work_unit.seed_indices)
    domains = {
        domain.goal_cell: set(domain.candidates)
        for domain in work_unit.one_goal_domains
    }
    counts = Counter(
        cell for index in selected for cell in records[index].box_cells
    )
    forced = []
    while True:
        saturated = {
            cell for cell, multiplicity in counts.items()
            if multiplicity == (1 if (goal_mask >> cell) & 1 else 2)
        }
        domains = {
            goal: {
                candidate for candidate in candidates
                if candidate not in selected
                and not saturated.intersection(records[candidate].box_cells)
            }
            for goal, candidates in domains.items()
        }
        if any(not candidates for candidates in domains.values()):
            raise RuntimeError("block-26 brute propagation emptied a goal domain")
        active = set().union(*domains.values()) if domains else set()
        touching = [[] for _ in range(729)]
        for candidate in active:
            for cell in records[candidate].box_cells:
                touching[cell].append(candidate)
        units = []
        for cell, multiplicity in counts.items():
            if (goal_mask >> cell) & 1 or not (multiplicity & 1):
                continue
            if not touching[cell]:
                raise RuntimeError("block-26 brute propagation found an empty unit")
            if len(touching[cell]) == 1:
                units.append(touching[cell][0])
        if not units:
            relevant = set(counts) | set(goal_cells())
            closed = tuple(sorted(cell for cell in relevant if not touching[cell]))
            frozen_domains = tuple(sorted(
                (goal, tuple(sorted(candidates)))
                for goal, candidates in domains.items()
            ))
            return (
                tuple(sorted(selected)), tuple(forced), frozen_domains, closed
            )
        candidate = min(set(units))
        containing = [goal for goal, candidates in domains.items()
                      if candidate in candidates]
        if len(containing) != 1:
            raise RuntimeError("block-26 brute force found an untyped forced column")
        del domains[containing[0]]
        selected.add(candidate)
        forced.append(candidate)
        counts.update(records[candidate].box_cells)


def _generic_glued_dependency_replays() -> bool:
    fixture = glued_rectangles_fixture()
    cells = tuple(sorted({cell for box in fixture.boxes for cell in box.cells}))
    ordinal = {cell: index for index, cell in enumerate(cells)}
    terms = []
    for label, box in enumerate(fixture.boxes):
        flatness = local_flatness(box.profile)
        table = local_cost_table(box.profile)
        terms.append(PartialSignTerm(
            label,
            tuple(ordinal[cell] for cell in box.cells),
            flatness.rectangle_rows,
            tuple(LocalSignState(state.occurrence_state, state.minimum_cost)
                  for state in table.states),
        ))
    goals = tuple(sorted(ordinal[cell] for cell in fixture.goal_cells))
    closed = tuple(sorted(ordinal.values()))
    zero_sha = "0" * 64
    one_sha = "1" * 64
    projected = build_projected_sign_state(
        tuple(terms), goals, closed,
        active_domain_digest=zero_sha, branch_digest=one_sha,
    )
    dependency = projected.charged_dependency
    return (
        not projected.feasible
        and dependency is not None
        and rebuild_and_verify_partial_dependency(
            tuple(terms), goals, closed,
            active_domain_digest=zero_sha,
            branch_digest=one_sha,
            certificate=dependency,
        )
    )


def run_structural_rule_controls() -> StructuralRuleControlSummary:
    """Exercise every live structural rule on a deterministic bounded input."""

    records = compile_columns()
    metrics_calls = Counter()
    metrics_prunes = Counter()
    exercised = set()

    def observe(kernel: LiveCompletionKernel) -> None:
        for metric in kernel.rule_metrics():
            metrics_calls[metric.rule] += metric.calls
            metrics_prunes[metric.rule] += metric.prunes
            if metric.calls:
                exercised.add(metric.rule)

    naive_by_goal = {
        record.goal_pins[0]: record.index
        for record in records
        if record.goal_bucket == 1 and record.profile == "111"
    }

    overflow_seeds = (3_617, 18_732, 23_104, 25_680)
    covered = {cell for index in overflow_seeds
               for cell in records[index].goal_pins}
    overflow_domains = {
        cell: (naive_by_goal[cell],)
        for cell in goal_cells() if cell not in covered
    }
    overflow_work = build_live_work_unit(
        BranchSpec(23, 0, 19, 4, 0, "clean-complete"),
        overflow_seeds,
        one_goal_overrides=overflow_domains,
        zero_goal_override=(),
        require_canonical_root=False,
        source_key="structural-control-overflow",
    )
    overflow_kernel = LiveCompletionKernel(
        overflow_work, _cheap_live_config("clean-complete")
    )
    overflow = overflow_kernel.root()
    observe(overflow_kernel)
    gf2_overflow_work = build_live_work_unit(
        BranchSpec(23, 0, 19, 4, 0, "gf2-complete"),
        overflow_seeds,
        one_goal_overrides=overflow_domains,
        zero_goal_override=(),
        require_canonical_root=False,
        source_key="structural-control-overflow-gf2-scope",
    )
    gf2_overflow_kernel = LiveCompletionKernel(
        gf2_overflow_work, _cheap_live_config("gf2-complete")
    )
    gf2_overflow_kernel.root()
    gf2_overflow_metrics = {
        metric.rule: metric for metric in gf2_overflow_kernel.rule_metrics()
    }

    _, base_block = block26_distractor_work_unit("clean-complete")
    block_domains = {
        domain.goal_cell: domain.candidates
        for domain in base_block.one_goal_domains
    }
    block_domains[20] = (475,)
    quota_work = build_live_work_unit(
        base_block.branch,
        base_block.seed_indices,
        one_goal_overrides=block_domains,
        zero_goal_override=(),
        require_canonical_root=False,
        source_key="structural-control-quota",
    )
    quota_kernel = LiveCompletionKernel(
        quota_work, _cheap_live_config("clean-complete")
    )
    quota = quota_kernel.root()
    observe(quota_kernel)

    block_domains = {
        domain.goal_cell: domain.candidates
        for domain in base_block.one_goal_domains
    }
    block_domains[20] = (92, 100)
    unit_work = build_live_work_unit(
        base_block.branch,
        base_block.seed_indices,
        one_goal_overrides=block_domains,
        zero_goal_override=(),
        require_canonical_root=False,
        source_key="structural-control-unit-empty",
    )
    unit_kernel = LiveCompletionKernel(
        unit_work, _cheap_live_config("clean-complete")
    )
    unit_root = unit_kernel.root()
    unit = unit_kernel.apply(unit_root.state, 100) if unit_root.state else unit_root
    observe(unit_kernel)

    block_kernel = LiveCompletionKernel(
        base_block,
        _cheap_live_config(
            "clean-complete", enable_partial_sign=True,
        ),
    )
    block_root = block_kernel.root()
    observe(block_kernel)
    brute = _brute_block26_fixed_point(base_block)
    propagation_ok = bool(block_root.state) and (
        block_root.state.selected == brute[0]
        and block_root.state.forced_columns == brute[1]
        and tuple((domain.goal_cell, domain.candidates)
                  for domain in block_root.state.one_goal_domains) == brute[2]
    )
    closure_ok = bool(block_root.state) and block_root.state.closed_cells == brute[3]

    capacity_seeds = (39_836, 49_344, 60_359, 80_941)
    covered = {cell for index in capacity_seeds
               for cell in records[index].goal_pins}
    capacity_domains = {
        cell: (naive_by_goal[cell],)
        for cell in goal_cells() if cell not in covered
    }
    capacity_domains[10] = (
        19_053, 20_672, 20_673, 21_114, 21_126, 21_216, 21_303,
        22_697, 23_327, 23_328, 25_119, 25_164, 25_173, 27_290,
        27_378, 29_313, 29_315, 29_403, 29_405, 33_264, 33_276,
        33_354,
    )
    capacity_domains[610] = (
        44_745, 44_763, 45_105, 45_123, 45_933, 56_895, 56_922,
        57_268, 57_273, 58_362, 58_443, 67_393, 68_563, 68_568,
        75_120, 75_138, 76_290, 82_660, 82_743, 86_703, 86_710,
        86_793, 86_800, 89_295, 89_322, 90_735,
    )
    capacity_work = build_live_work_unit(
        BranchSpec(23, 0, 19, 4, 0, "clean-complete"),
        capacity_seeds,
        one_goal_overrides=capacity_domains,
        zero_goal_override=(),
        require_canonical_root=False,
        source_key="structural-control-capacity",
    )
    capacity_kernel = LiveCompletionKernel(
        capacity_work,
        _cheap_live_config("clean-complete", enable_typed_capacity=True),
    )
    capacity = capacity_kernel.root()
    observe(capacity_kernel)

    naive = naive_u3_fixture()
    naive_domains = {
        records[index].goal_pins[0]: (index,) for index in naive.indices
    }
    changed = dict(naive_domains)
    changed_goal = min(changed)
    changed[changed_goal] = (next(
        record.index for record in records
        if record.goal_pins == (changed_goal,) and record.profile != "111"
    ),)
    odd_work = build_live_work_unit(
        BranchSpec(27, 0, 27, 0, 0, "clean-complete"), (),
        one_goal_overrides=changed, zero_goal_override=(),
        require_canonical_root=False, source_key="structural-control-odd",
    )
    odd_kernel = LiveCompletionKernel(
        odd_work,
        _cheap_live_config("clean-complete", enable_odd_111=True),
    )
    odd = odd_kernel.root()
    observe(odd_kernel)
    gf2_work = build_live_work_unit(
        BranchSpec(27, 0, 27, 0, 0, "gf2-complete"), (),
        one_goal_overrides=changed, zero_goal_override=(),
        require_canonical_root=False, source_key="structural-control-odd-gf2",
    )
    gf2_kernel = LiveCompletionKernel(
        gf2_work,
        _cheap_live_config(
            "gf2-complete",
            enable_odd_111=True,
            enable_partial_sign=True,
        ),
    )
    gf2 = gf2_kernel.root()
    gf2_metrics = {metric.rule: metric for metric in gf2_kernel.rule_metrics()}
    observe(gf2_kernel)

    span_domains = dict(naive_domains)
    span_domains[min(span_domains)] = (9,)
    span_work = build_live_work_unit(
        BranchSpec(27, 0, 27, 0, 0, "clean-complete"), (),
        one_goal_overrides=span_domains, zero_goal_override=(),
        require_canonical_root=False, source_key="structural-control-span",
    )
    span_kernel = LiveCompletionKernel(
        span_work,
        _cheap_live_config(
            "clean-complete", enable_residual_span=True,
            span_activation_remaining=27,
        ),
    )
    span = span_kernel.root()
    observe(span_kernel)

    component_kernel = LiveCompletionKernel(
        base_block, _cheap_live_config("clean-complete")
    )
    component_support = (1, 3, 18)
    component_counts = Counter(
        cell for index in component_support
        for cell in component_kernel.records[index].box_cells
    )
    incidence = component_kernel._partial_incidence(
        component_support, component_counts, set(component_counts)
    )
    component_ok = (
        incidence.closed_unpinned_components == (component_support,)
        and len(incidence.closed_twofold_junk_edges) == 2
    )
    exercised.add("closed-unpinned-component-observed")

    partial_ok = _generic_glued_dependency_replays()
    if partial_ok:
        exercised.add("partial-sign-charged-dependency")

    expected_prunes = {
        "clean-multiplicity-overflow": overflow,
        "typed-domain-quota-failure": quota,
        "junk-unit-domain-empty": unit,
        "odd-111-unreachable": odd,
        "typed-junk-capacity": capacity,
        "residual-outside-active-span": span,
    }
    rejection_ok = all(
        transition.rejection is not None
        and transition.rejection.rule == rule
        and metrics_prunes[rule] >= 1
        for rule, transition in expected_prunes.items()
    )
    telemetry_ok = (
        rejection_ok
        and all(metrics_calls[rule] >= 1 for rule in LIVE_STRUCTURAL_RULES)
        and metrics_calls["junk-unit-force"] >= 1
        and metrics_calls["closure"] >= 1
    )
    return StructuralRuleControlSummary(
        tuple(sorted(exercised)),
        propagation_ok,
        closure_ok,
        bool(
            odd.rejection
            and odd.rejection.rule == "odd-111-unreachable"
            and gf2.rejection is None
            and gf2.state is not None
            and gf2.state.projected_sign is None
            and not gf2_metrics["odd-111-unreachable"].enabled
            and gf2_metrics["odd-111-unreachable"].prunes == 0
            and not gf2_metrics["partial-sign-charged-dependency"].enabled
            and gf2_metrics["partial-sign-charged-dependency"].calls == 0
            and gf2_metrics["partial-sign-charged-dependency"].prunes == 0
            and not gf2_overflow_metrics["clean-multiplicity-overflow"].enabled
            and gf2_overflow_metrics["clean-multiplicity-overflow"].calls == 0
            and gf2_overflow_metrics["clean-multiplicity-overflow"].prunes == 0
        ),
        partial_ok,
        component_ok,
        telemetry_ok,
    )


__all__ = [
    "DISTRACTOR_COLUMNS",
    "MatchedModeAudit",
    "StructuralRuleControlSummary",
    "block26_distractor_work_unit",
    "naive27_live_work_unit",
    "run_block26_vertical_slice",
    "run_matched_mode_audit",
    "run_naive27_vertical_slice",
    "run_structural_rule_controls",
]
