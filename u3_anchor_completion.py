"""Exact multiple-choice parity completion for anchored boundary problems.

The strict J.0 roots are all rejected before dynamic programming, but the
solver is retained as small reusable infrastructure for the next widened
boundary lane and is checked against an independent recursive enumerator.
"""

from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache
from typing import Iterable, Sequence

from u3_anchor import AnchoredRoot, flexible_margin_domains, spatial_class
from u3_branch import stable_digest
from u3_compiler import compile_columns


class BoundaryCompletionError(ValueError):
    """A parity problem, frontier, or claimed completion is malformed."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise BoundaryCompletionError(message)


@dataclass(frozen=True, slots=True)
class ParityOption:
    key: int
    labels: tuple[int, ...] = ()

    def __post_init__(self) -> None:
        _require(type(self.key) is int and self.key >= 0,
                 "parity option key must be a nonnegative integer")
        _require(type(self.labels) is tuple
                 and self.labels == tuple(sorted(set(self.labels)))
                 and all(type(label) is int and label >= 0
                         for label in self.labels),
                 "parity option labels must be canonical distinct integers")


@dataclass(frozen=True, slots=True)
class ParityDomain:
    key: int
    options: tuple[ParityOption, ...]

    def __post_init__(self) -> None:
        _require(type(self.key) is int and self.key >= 0,
                 "parity domain key must be a nonnegative integer")
        _require(type(self.options) is tuple and self.options
                 and all(type(option) is ParityOption for option in self.options),
                 "parity domain must contain typed options")
        _require(len({option.key for option in self.options}) == len(self.options),
                 "option keys must be distinct inside a domain")


@dataclass(frozen=True, slots=True)
class ParityProblem:
    domains: tuple[ParityDomain, ...]
    rhs_labels: tuple[int, ...]
    name: str = "parity_problem"

    def __post_init__(self) -> None:
        _require(type(self.domains) is tuple
                 and all(type(domain) is ParityDomain for domain in self.domains),
                 "parity problem domains are malformed")
        _require(len({domain.key for domain in self.domains}) == len(self.domains),
                 "parity domain keys must be distinct")
        _require(self.rhs_labels == tuple(sorted(set(self.rhs_labels)))
                 and all(type(label) is int and label >= 0 for label in self.rhs_labels),
                 "parity RHS labels must be canonical and distinct")
        _require(type(self.name) is str and self.name,
                 "parity problem must be named")

    @property
    def problem_sha256(self) -> str:
        return stable_digest({
            "name": self.name,
            "rhs_labels": list(self.rhs_labels),
            "domains": [{
                "key": domain.key,
                "options": [{"key": option.key, "labels": list(option.labels)}
                            for option in domain.options],
            } for domain in self.domains],
        })


@dataclass(frozen=True, slots=True)
class ParityFrontier:
    problem_sha256: str
    domain_order: tuple[int, ...]
    next_layer: int
    labels: tuple[int, ...]
    target_mask: int
    states: tuple[tuple[int, int, tuple[int, ...]], ...]
    transitions: int
    peak_states: int

    def __post_init__(self) -> None:
        _require(type(self.problem_sha256) is str and len(self.problem_sha256) == 64,
                 "frontier problem digest is malformed")
        _require(type(self.next_layer) is int and 0 <= self.next_layer <= len(self.domain_order),
                 "frontier layer is out of range")
        _require(type(self.domain_order) is tuple
                 and len(self.domain_order) == len(set(self.domain_order))
                 and all(type(key) is int and key >= 0 for key in self.domain_order),
                 "frontier domain order is malformed")
        _require(type(self.labels) is tuple
                 and self.labels == tuple(sorted(set(self.labels)))
                 and all(type(label) is int and label >= 0 for label in self.labels),
                 "frontier labels are malformed")
        _require(type(self.target_mask) is int
                 and 0 <= self.target_mask < (1 << len(self.labels)),
                 "frontier target mask is malformed")
        _require(type(self.states) is tuple
                 and all(type(row) is tuple and len(row) == 3
                         and type(row[0]) is int
                         and 0 <= row[0] < (1 << len(self.labels))
                         and type(row[1]) is int and row[1] > 0
                         and type(row[2]) is tuple
                         and len(row[2]) == self.next_layer
                         and all(type(key) is int and key >= 0 for key in row[2])
                         for row in self.states)
                 and tuple(row[0] for row in self.states)
                 == tuple(sorted({row[0] for row in self.states})),
                 "frontier states are malformed")
        _require(type(self.transitions) is int and self.transitions >= 0
                 and type(self.peak_states) is int and self.peak_states >= 1,
                 "frontier counters are malformed")


@dataclass(frozen=True, slots=True)
class ParitySolveResult:
    problem_sha256: str
    backend: str
    completed: bool
    solution_count: int | None
    first_witness: tuple[int, ...] | None
    transitions: int
    peak_states: int
    rejection: str | None = None
    frontier: ParityFrontier | None = None

    def __post_init__(self) -> None:
        _require(self.backend in ("frontier_dp", "recursive_reference"),
                 "unknown boundary backend")
        _require(type(self.completed) is bool
                 and type(self.transitions) is int and self.transitions >= 0
                 and type(self.peak_states) is int and self.peak_states >= 0,
                 "boundary result counters are malformed")
        _require((self.completed and self.solution_count is not None
                  and self.frontier is None)
                 or (not self.completed and self.solution_count is None
                     and type(self.frontier) is ParityFrontier),
                 "boundary completion/frontier status is inconsistent")
        if self.solution_count == 0:
            _require(self.first_witness is None,
                     "zero-solution result contains a witness")
        if self.solution_count is not None and self.solution_count > 0:
            _require(type(self.first_witness) is tuple,
                     "positive result omitted its first witness")

    def to_data(self) -> dict[str, object]:
        return {
            "kind": "plan8_parity_solve",
            "problem_sha256": self.problem_sha256,
            "backend": self.backend,
            "completed": self.completed,
            "solution_count": self.solution_count,
            "first_witness": (None if self.first_witness is None
                              else list(self.first_witness)),
            "transitions": self.transitions,
            "peak_states": self.peak_states,
            "rejection": self.rejection,
            "frontier_layer": (None if self.frontier is None
                               else self.frontier.next_layer),
        }


def _ordered_domains(
    problem: ParityProblem, domain_order: Sequence[int] | None
) -> tuple[ParityDomain, ...]:
    if domain_order is None:
        return tuple(sorted(problem.domains, key=lambda domain: domain.key))
    order = tuple(domain_order)
    _require(order == tuple(dict.fromkeys(order))
             and set(order) == {domain.key for domain in problem.domains},
             "domain order does not permute the problem domains")
    by_key = {domain.key: domain for domain in problem.domains}
    return tuple(by_key[key] for key in order)


def _compiled_problem(
    problem: ParityProblem, domain_order: Sequence[int] | None
) -> tuple[tuple[ParityDomain, ...], tuple[int, ...], dict[int, int], int,
           tuple[tuple[int, ...], ...], tuple[int, ...]]:
    domains = _ordered_domains(problem, domain_order)
    labels = tuple(sorted(set(problem.rhs_labels) | {
        label for domain in domains for option in domain.options
        for label in option.labels
    }))
    bit = {label: 1 << ordinal for ordinal, label in enumerate(labels)}
    target = sum(bit[label] for label in problem.rhs_labels)
    option_masks = tuple(tuple(sum(bit[label] for label in option.labels)
                               for option in domain.options)
                         for domain in domains)
    suffix = [0] * (len(domains) + 1)
    for layer in range(len(domains) - 1, -1, -1):
        union = 0
        for mask in option_masks[layer]:
            union |= mask
        suffix[layer] = suffix[layer + 1] | union
    return domains, labels, bit, target, option_masks, tuple(suffix)


def _advance_layer(
    states: dict[int, tuple[int, tuple[int, ...]]],
    options: tuple[ParityOption, ...],
    masks: tuple[int, ...],
    target: int,
    remaining_mask: int,
) -> tuple[dict[int, tuple[int, tuple[int, ...]]], int]:
    """Apply one canonical DP layer and retain exact counting multiplicity."""

    output: dict[int, tuple[int, tuple[int, ...]]] = {}
    transitions = 0
    for parity, (count, witness) in states.items():
        for option, option_mask in zip(options, masks):
            transitions += 1
            new_parity = parity ^ option_mask
            if (target ^ new_parity) & ~remaining_mask:
                continue
            new_witness = witness + (option.key,)
            if new_parity in output:
                old_count, old_witness = output[new_parity]
                output[new_parity] = (
                    old_count + count,
                    min(old_witness, new_witness),
                )
            else:
                output[new_parity] = (count, new_witness)
    return output, transitions


def _replay_prefix(
    domains: tuple[ParityDomain, ...],
    option_masks: tuple[tuple[int, ...], ...],
    suffix: tuple[int, ...],
    target: int,
    stop_layer: int,
) -> tuple[dict[int, tuple[int, tuple[int, ...]]], int, int]:
    """Rebuild a claimed frontier prefix instead of trusting stored states."""

    states: dict[int, tuple[int, tuple[int, ...]]] = {0: (1, ())}
    transitions = 0
    peak = 1
    for layer in range(stop_layer):
        states, added = _advance_layer(
            states, domains[layer].options, option_masks[layer],
            target, suffix[layer + 1],
        )
        transitions += added
        peak = max(peak, len(states))
        if not states:
            break
    return states, transitions, peak


def solve_parity(
    problem: ParityProblem,
    *,
    domain_order: Sequence[int] | None = None,
    max_transitions: int | None = None,
    frontier: ParityFrontier | None = None,
) -> ParitySolveResult:
    """Count exact solutions with a resumable layer-boundary frontier DP."""

    _require(type(problem) is ParityProblem, "solver requires a parity problem")
    _require(max_transitions is None
             or (type(max_transitions) is int and max_transitions >= 0),
             "transition cap must be null or nonnegative")
    domains, labels, _, target, option_masks, suffix = _compiled_problem(
        problem, domain_order if frontier is None else frontier.domain_order
    )
    order = tuple(domain.key for domain in domains)
    if frontier is None:
        layer = 0
        states: dict[int, tuple[int, tuple[int, ...]]] = {0: (1, ())}
        transitions = 0
        peak = 1
    else:
        _require(frontier.problem_sha256 == problem.problem_sha256
                 and frontier.domain_order == order
                 and frontier.labels == labels
                 and frontier.target_mask == target,
                 "frontier belongs to another problem or ordering")
        layer = frontier.next_layer
        states, transitions, peak = _replay_prefix(
            domains, option_masks, suffix, target, layer
        )
        canonical_states = tuple(
            (mask, count, witness)
            for mask, (count, witness) in sorted(states.items())
        )
        _require(frontier.states == canonical_states
                 and frontier.transitions == transitions
                 and frontier.peak_states == peak,
                 "frontier contents differ from an exact prefix replay")

    if (target ^ 0) & ~suffix[layer] and layer == 0:
        return ParitySolveResult(
            problem.problem_sha256, "frontier_dp", True, 0, None,
            transitions, peak, "uncovered_rhs_label",
        )

    while layer < len(domains):
        options = domains[layer].options
        estimated = len(states) * len(options)
        if max_transitions is not None and transitions + estimated > max_transitions:
            stored = tuple((mask, count, witness)
                           for mask, (count, witness) in sorted(states.items()))
            stopped = ParityFrontier(
                problem.problem_sha256, order, layer, labels, target, stored,
                transitions, peak,
            )
            return ParitySolveResult(
                problem.problem_sha256, "frontier_dp", False, None, None,
                transitions, peak, "transition_cap", stopped,
            )
        states, added = _advance_layer(
            states, options, option_masks[layer], target, suffix[layer + 1]
        )
        transitions += added
        peak = max(peak, len(states))
        layer += 1
        if not states:
            break

    count, witness = states.get(target, (0, ()))
    return ParitySolveResult(
        problem.problem_sha256,
        "frontier_dp",
        True,
        count,
        witness if count else None,
        transitions,
        peak,
        "no_solution" if count == 0 else None,
    )


def recursive_reference(problem: ParityProblem) -> ParitySolveResult:
    """Independently enumerate choices; intended for controls and tiny audits."""

    _require(type(problem) is ParityProblem,
             "reference solver requires a parity problem")
    domains = tuple(sorted(problem.domains, key=lambda domain: domain.key))
    target = set(problem.rhs_labels)
    count = 0
    first: tuple[int, ...] | None = None
    transitions = 0

    def visit(layer: int, parity: set[int], witness: tuple[int, ...]) -> None:
        nonlocal count, first, transitions
        if layer == len(domains):
            if parity == target:
                count += 1
                if first is None or witness < first:
                    first = witness
            return
        for option in domains[layer].options:
            transitions += 1
            changed = set(parity)
            for label in option.labels:
                if label in changed:
                    changed.remove(label)
                else:
                    changed.add(label)
            visit(layer + 1, changed, witness + (option.key,))

    visit(0, set(), ())
    return ParitySolveResult(
        problem.problem_sha256,
        "recursive_reference",
        True,
        count,
        first,
        transitions,
        0,
        "no_solution" if count == 0 else None,
    )


def problem_from_root(root: AnchoredRoot) -> ParityProblem:
    """Rebuild a root's reduced problem from literal dictionary columns."""

    from u3_anchor import verify_anchored_root

    verify_anchored_root(root)
    records = compile_columns()
    domains = flexible_margin_domains()
    typed = []
    for goal in root.unmatched_goals:
        options = []
        for index in domains[goal]:
            junk = records[index].junk_cells
            _require(len(junk) in (0, 1), "J.0 option has more than one junk label")
            options.append(ParityOption(index, tuple(junk)))
        typed.append(ParityDomain(goal, tuple(options)))
    rhs = tuple(_mask_cells(root.boundary_mask))
    return ParityProblem(tuple(typed), rhs, f"anchored_root_{root.ordinal}")


def widened_margin_problem(root: AnchoredRoot) -> ParityProblem:
    """Compile the next-lane boundary problem with flexible choices retained.

    Each unmatched goal may choose any margin cover-one column.  This strictly
    adjoins the nonlinear ``122/212/221/222`` options to J.0, and the parity
    option carries the complete three- or seven-cell junk mask when needed.
    Coefficient feasibility remains a later, separate gate.
    """

    from u3_anchor import verify_anchored_root

    verify_anchored_root(root)
    records = compile_columns()
    by_goal: dict[int, list[ParityOption]] = {
        goal: [] for goal in root.unmatched_goals
    }
    for record in records:
        if (record.goal_bucket == 1
                and record.goal_pins[0] in by_goal
                and spatial_class(record) == "margin"):
            by_goal[record.goal_pins[0]].append(
                ParityOption(record.index, tuple(record.junk_cells))
            )
    domains = tuple(
        ParityDomain(goal, tuple(by_goal[goal]))
        for goal in root.unmatched_goals
    )
    _require(all(len(domain.options) > 25 for domain in domains)
             and all(set(flexible_margin_domains()[domain.key])
                     <= {option.key for option in domain.options}
                     for domain in domains),
             "widened margin domain failed to retain every flexible option")
    return ParityProblem(
        domains,
        tuple(_mask_cells(root.boundary_mask)),
        f"anchored_margin_widening_{root.ordinal}",
    )


def _mask_cells(mask: int) -> Iterable[int]:
    value = mask
    while value:
        bit = value & -value
        yield bit.bit_length() - 1
        value ^= bit


def planted_problem(root: AnchoredRoot) -> ParityProblem:
    """Make a positive solver control from real domains but a synthetic RHS."""

    problem = problem_from_root(root)
    labels: set[int] = set()
    for domain in problem.domains:
        option = domain.options[domain.key % len(domain.options)]
        for label in option.labels:
            if label in labels:
                labels.remove(label)
            else:
                labels.add(label)
    return ParityProblem(problem.domains, tuple(sorted(labels)),
                         f"planted_from_root_{root.ordinal}")


@lru_cache(maxsize=1)
def solver_control_report() -> dict[str, object]:
    """Run exact tiny controls, order checks, resume, and a planted U3 problem."""

    controls = (
        ParityProblem((), (), "empty_positive"),
        ParityProblem((), (7,), "empty_negative"),
        ParityProblem((ParityDomain(0, (
            ParityOption(0), ParityOption(1, (7,)), ParityOption(2, (7,))
        )),), (7,), "duplicate_label_count"),
        ParityProblem((
            ParityDomain(0, (ParityOption(0), ParityOption(1, (7,)))),
            ParityDomain(1, (ParityOption(2), ParityOption(3, (7,)))),
        ), (), "two_domain_even"),
        ParityProblem((
            ParityDomain(0, (ParityOption(0), ParityOption(1, (7,)))),
            ParityDomain(1, (ParityOption(2), ParityOption(3, (7,)))),
        ), (7,), "two_domain_odd"),
        ParityProblem((ParityDomain(0, (
            ParityOption(0),
            ParityOption(1, (1, 2, 3, 4, 5, 6, 7)),
        )),), (1, 2, 3, 4, 5, 6, 7), "seven_junk_mask"),
    )
    expected = (1, 0, 2, 2, 2, 1)
    rows = []
    for problem, count in zip(controls, expected):
        dynamic = solve_parity(problem)
        reference = recursive_reference(problem)
        _require(dynamic.completed and dynamic.solution_count == count
                 and reference.solution_count == count,
                 f"boundary control {problem.name} disagrees")
        rows.append({
            "name": problem.name,
            "count": count,
            "dp_transitions": dynamic.transitions,
            "reference_transitions": reference.transitions,
        })

    order_problem = controls[-2]
    reversed_result = solve_parity(order_problem, domain_order=(1, 0))
    _require(reversed_result.solution_count == 2,
             "boundary count depends on elimination order")

    from u3_anchor import anchored_roots

    resumable = planted_problem(anchored_roots()[0])
    stopped = solve_parity(resumable, max_transitions=0)
    _require(not stopped.completed and stopped.frontier is not None,
             "zero transition cap did not preserve a frontier")
    resumed = solve_parity(resumable, frontier=stopped.frontier)
    _require(resumed.completed and resumed.solution_count
             and resumed.solution_count > 0,
             "planted U3 boundary did not resume to a positive count")
    return {
        "kind": "plan8_boundary_solver_controls",
        "controls": rows,
        "elimination_order_count_invariant": True,
        "frontier_resume_positive": True,
        "multi_junk_masks_supported": True,
        "planted_solution_count": resumed.solution_count,
        "real_j0_solver_role": "uncovered_boundary_zero_transition_precheck_only",
    }


__all__ = [
    "BoundaryCompletionError", "ParityDomain", "ParityFrontier",
    "ParityOption", "ParityProblem", "ParitySolveResult", "planted_problem",
    "problem_from_root", "recursive_reference", "solve_parity",
    "solver_control_report",
    "widened_margin_problem",
]
