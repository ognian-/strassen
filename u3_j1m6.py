"""Exact core-first support solver for Plan 9's ``J.1m_6`` stratum.

The active word has six nonlinear margin cover-one terms, one on each of a
root's six seed ports and in six distinct unmatched-goal domains.  Its other
seven domains use the original flexible zero/singleton-junk choices.  This
module keeps those two layers separate:

* nonlinear cores are ordered as concrete six-port transversals;
* the complete off-port XOR is tested before flexible work;
* flexible existence is a seven-domain matching theorem; and
* exact flexible counts use multiple-choice parity, retaining concrete
  column preimages (including solutions made from cancelling pairs).

Half-open core-ordinal shards make bounded runs deterministic.  A frontier is
only the first unvisited ordinal plus a digest of the completed segment, so it
can be replayed without serializing a trusted search state.
"""

from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
from functools import lru_cache
from time import monotonic
from typing import Iterable, Sequence

from u3_anchor import (
    AnchoredRoot,
    anchored_roots,
    fixed_anchor,
    flexible_margin_domains,
    residual_goals,
    spatial_class,
    verify_anchored_root,
)
from u3_anchor_completion import (
    ParityDomain,
    ParityOption,
    ParityProblem,
    ParitySolveResult,
    solve_parity,
)
from u3_branch import stable_digest
from u3_compiler import compile_columns, raw_dictionary
from u3_flexible_lift import FLEXIBLE_PROFILES


J1M6_SCHEMA_VERSION = 1
NONLINEAR_PROFILES = ("122", "212", "221", "222")


class J1M6Error(ValueError):
    """A root problem, core, shard, frontier, or witness is malformed."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise J1M6Error(message)


def _is_digest(value: object) -> bool:
    return (type(value) is str and len(value) == 64
            and all(character in "0123456789abcdef" for character in value))


def _bits(cells: Iterable[int]) -> int:
    output = 0
    for cell in cells:
        _require(type(cell) is int and 0 <= cell < 729,
                 "cell label is outside the U3 chart")
        output |= 1 << cell
    return output


def _mask_cells(mask: int) -> tuple[int, ...]:
    _require(type(mask) is int and mask >= 0, "cell mask is malformed")
    output = []
    value = mask
    while value:
        bit = value & -value
        output.append(bit.bit_length() - 1)
        value ^= bit
    return tuple(output)


@dataclass(frozen=True, slots=True)
class NonlinearPortOption:
    """One concrete nonlinear column attached to exactly one root port."""

    port_cell: int
    goal: int
    column: int
    junk_mask: int
    off_port_mask: int
    profile: str

    def __post_init__(self) -> None:
        _require(type(self.port_cell) is int and 0 <= self.port_cell < 729,
                 "nonlinear option port is malformed")
        _require(type(self.goal) is int and 0 <= self.goal < 729,
                 "nonlinear option goal is malformed")
        _require(type(self.column) is int and 0 <= self.column < 91_125,
                 "nonlinear option column is malformed")
        _require(type(self.junk_mask) is int and self.junk_mask > 0,
                 "nonlinear option junk mask is malformed")
        port_bit = 1 << self.port_cell
        _require(self.junk_mask & port_bit
                 and self.off_port_mask == (self.junk_mask ^ port_bit)
                 and not (self.off_port_mask & port_bit),
                 "nonlinear option did not split into one port and off-port junk")
        _require(self.profile in NONLINEAR_PROFILES,
                 "port option is not nonlinear")
        expected = 6 if self.profile == "222" else 2
        _require(self.off_port_mask.bit_count() == expected,
                 "nonlinear option off-port weight changed")

    def to_data(self) -> dict[str, object]:
        return {
            "port": self.port_cell,
            "goal": self.goal,
            "column": self.column,
            "profile": self.profile,
            "junk_cells": list(_mask_cells(self.junk_mask)),
        }


@dataclass(frozen=True, slots=True)
class NonlinearPortDomain:
    port_cell: int
    options: tuple[NonlinearPortOption, ...]

    def __post_init__(self) -> None:
        _require(type(self.port_cell) is int and 0 <= self.port_cell < 729,
                 "nonlinear port domain key is malformed")
        _require(type(self.options) is tuple and self.options
                 and all(type(option) is NonlinearPortOption
                         for option in self.options),
                 "nonlinear port domain is empty or untyped")
        _require(all(option.port_cell == self.port_cell for option in self.options),
                 "nonlinear option belongs to another port")
        _require(tuple((option.goal, option.column) for option in self.options)
                 == tuple(sorted((option.goal, option.column)
                                 for option in self.options)),
                 "nonlinear port options are not in canonical order")
        _require(len({option.column for option in self.options}) == len(self.options),
                 "nonlinear port domain repeats a concrete column")


@dataclass(frozen=True, slots=True)
class FlexibleOption:
    """One concrete flexible zero- or singleton-junk column."""

    column: int
    junk_mask: int

    def __post_init__(self) -> None:
        _require(type(self.column) is int and self.column >= 0,
                 "flexible option column is malformed")
        _require(type(self.junk_mask) is int and self.junk_mask >= 0
                 and self.junk_mask.bit_count() <= 1,
                 "flexible option must have zero or one junk label")


@dataclass(frozen=True, slots=True)
class FlexibleDomain:
    goal: int
    options: tuple[FlexibleOption, ...]

    def __post_init__(self) -> None:
        _require(type(self.goal) is int and self.goal >= 0,
                 "flexible domain goal is malformed")
        _require(type(self.options) is tuple and self.options
                 and all(type(option) is FlexibleOption for option in self.options),
                 "flexible domain is empty or untyped")
        _require(tuple(option.column for option in self.options)
                 == tuple(sorted(option.column for option in self.options)),
                 "flexible options are not in concrete-column order")
        _require(len({option.column for option in self.options}) == len(self.options),
                 "flexible domain repeats a concrete column")
        _require(sum(option.junk_mask == 0 for option in self.options) == 1,
                 "flexible domain needs exactly one zero-junk option")

    @property
    def zero_option(self) -> FlexibleOption:
        return next(option for option in self.options if option.junk_mask == 0)


@dataclass(frozen=True, slots=True)
class J1M6Problem:
    """A literal root-local six-port problem compiled from canonical columns."""

    root_ordinal: int
    root_sha256: str
    seed_indices: tuple[int, int, int]
    boundary_mask: int
    unmatched_goals: tuple[int, ...]
    port_domains: tuple[NonlinearPortDomain, ...]
    flexible_domains: tuple[FlexibleDomain, ...]

    def __post_init__(self) -> None:
        _require(type(self.root_ordinal) is int and self.root_ordinal >= 0,
                 "J.1m6 root ordinal is malformed")
        _require(_is_digest(self.root_sha256), "J.1m6 root digest is malformed")
        _require(type(self.seed_indices) is tuple and len(self.seed_indices) == 3
                 and len(set(self.seed_indices)) == 3,
                 "J.1m6 seed tuple is malformed")
        _require(type(self.boundary_mask) is int
                 and self.boundary_mask.bit_count() == 6,
                 "J.1m6 boundary must contain six ports")
        _require(self.unmatched_goals == tuple(sorted(set(self.unmatched_goals)))
                 and len(self.unmatched_goals) == 13,
                 "J.1m6 unmatched goals are malformed")
        ports = _mask_cells(self.boundary_mask)
        _require(type(self.port_domains) is tuple and len(self.port_domains) == 6
                 and tuple(domain.port_cell for domain in self.port_domains) == ports,
                 "J.1m6 port domains do not follow the six sorted ports")
        _require(type(self.flexible_domains) is tuple
                 and tuple(domain.goal for domain in self.flexible_domains)
                 == self.unmatched_goals,
                 "J.1m6 flexible domains do not follow unmatched goals")
        goals = set(self.unmatched_goals)
        _require(all(option.goal in goals for domain in self.port_domains
                     for option in domain.options),
                 "J.1m6 nonlinear option is pinned outside the root")

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "u3_j1m6_problem_v1",
            "schema_version": J1M6_SCHEMA_VERSION,
            "root_ordinal": self.root_ordinal,
            "root_sha256": self.root_sha256,
            "seed_indices": list(self.seed_indices),
            "boundary_cells": list(_mask_cells(self.boundary_mask)),
            "unmatched_goals": list(self.unmatched_goals),
            "port_domains": [{
                "port": domain.port_cell,
                "options": [option.to_data() for option in domain.options],
            } for domain in self.port_domains],
            "flexible_domains": [{
                "goal": domain.goal,
                "options": [{
                    "column": option.column,
                    "junk_cells": list(_mask_cells(option.junk_mask)),
                } for option in domain.options],
            } for domain in self.flexible_domains],
        }

    @property
    def problem_sha256(self) -> str:
        return stable_digest(self._payload())

    @property
    def ports(self) -> tuple[int, ...]:
        return tuple(domain.port_cell for domain in self.port_domains)


@lru_cache(maxsize=1)
def _nonlinear_margin_by_goal() -> dict[int, tuple[tuple[int, int, str], ...]]:
    records = compile_columns()
    residual = set(residual_goals())
    output: dict[int, list[tuple[int, int, str]]] = defaultdict(list)
    for record in records:
        if (record.goal_bucket == 1
                and record.goal_pins[0] in residual
                and spatial_class(record) == "margin"
                and record.profile not in FLEXIBLE_PROFILES):
            output[record.goal_pins[0]].append(
                (record.index, _bits(record.junk_cells), record.profile)
            )
    return {goal: tuple(rows) for goal, rows in output.items()}


@lru_cache(maxsize=128)
def _problem_from_ordinal(root_ordinal: int) -> J1M6Problem:
    roots = anchored_roots()
    _require(0 <= root_ordinal < len(roots), "root ordinal is out of range")
    root = roots[root_ordinal]
    records = compile_columns()
    nonlinear = _nonlinear_margin_by_goal()
    by_port: dict[int, list[NonlinearPortOption]] = {
        port: [] for port in _mask_cells(root.boundary_mask)
    }
    for goal in root.unmatched_goals:
        for column, junk_mask, profile in nonlinear[goal]:
            overlap = junk_mask & root.boundary_mask
            _require(overlap.bit_count() <= 1,
                     "a root-local nonlinear option reaches several ports")
            if not overlap:
                continue
            port = overlap.bit_length() - 1
            record = records[column]
            _require(record.expansion_mask == (1 << goal) ^ junk_mask,
                     "nonlinear cover-one option differs from goal plus junk")
            by_port[port].append(NonlinearPortOption(
                port, goal, column, junk_mask, junk_mask ^ overlap, profile,
            ))

    port_domains = tuple(NonlinearPortDomain(
        port, tuple(sorted(by_port[port], key=lambda option:
                           (option.goal, option.column)))
    ) for port in sorted(by_port))
    incidence_count = sum(len(domain.options) for domain in port_domains)
    _require(142 <= incidence_count <= 270,
             "root-local nonlinear port incidence count left its audit range")

    flexible_indices = flexible_margin_domains()
    flexible = []
    for goal in root.unmatched_goals:
        options = tuple(FlexibleOption(
            column, _bits(records[column].junk_cells)
        ) for column in flexible_indices[goal])
        _require(len(options) == 25
                 and all(records[option.column].expansion_mask
                         == (1 << goal) ^ option.junk_mask
                         for option in options),
                 "literal flexible domain changed")
        flexible.append(FlexibleDomain(goal, options))

    return J1M6Problem(
        root.ordinal,
        root.root_sha256,
        root.seed_indices,
        root.boundary_mask,
        root.unmatched_goals,
        port_domains,
        tuple(flexible),
    )


def problem_from_root(root: AnchoredRoot) -> J1M6Problem:
    """Compile a canonical root directly, rejecting a forged root record."""

    _require(type(root) is AnchoredRoot, "J.1m6 compiler requires an anchored root")
    verify_anchored_root(root)
    problem = _problem_from_ordinal(root.ordinal)
    _require(problem.root_sha256 == root.root_sha256,
             "root ordinal and literal root digest disagree")
    return problem


@lru_cache(maxsize=256)
def _suffix_counter(problem: J1M6Problem):
    """Return the reusable exact suffix counter for one immutable problem.

    Plan 11 replays many retained aggregate buckets from the same root.  The
    former per-call closure rebuilt the identical goal-subset table for every
    replay; caching the closure preserves the canonical recurrence while
    making ordinal witnesses genuinely cheap to revisit.
    """
    goal_bit = {goal: 1 << ordinal
                for ordinal, goal in enumerate(problem.unmatched_goals)}

    @lru_cache(maxsize=None)
    def count(layer: int, used: int) -> int:
        if layer == len(problem.port_domains):
            return 1
        total = 0
        for option in problem.port_domains[layer].options:
            bit = goal_bit[option.goal]
            if not (used & bit):
                total += count(layer + 1, used | bit)
        return total

    return goal_bit, count


def transversal_count(problem: J1M6Problem) -> int:
    """Return the exact concrete six-distinct-goal transversal population."""

    _require(type(problem) is J1M6Problem, "transversal counter needs a problem")
    _, count = _suffix_counter(problem)
    return count(0, 0)


@dataclass(frozen=True, slots=True)
class J1M6Core:
    problem_sha256: str
    root_ordinal: int
    ordinal: int
    choices: tuple[NonlinearPortOption, ...]
    rho_mask: int

    def __post_init__(self) -> None:
        _require(_is_digest(self.problem_sha256), "core problem digest is malformed")
        _require(type(self.root_ordinal) is int and self.root_ordinal >= 0
                 and type(self.ordinal) is int and self.ordinal >= 0,
                 "core ordinals are malformed")
        _require(type(self.choices) is tuple and len(self.choices) == 6
                 and all(type(choice) is NonlinearPortOption
                         for choice in self.choices),
                 "J.1m6 core must contain six typed choices")
        _require(tuple(choice.port_cell for choice in self.choices)
                 == tuple(sorted(choice.port_cell for choice in self.choices))
                 and len({choice.goal for choice in self.choices}) == 6
                 and len({choice.column for choice in self.choices}) == 6,
                 "J.1m6 core is not a six-port/six-goal transversal")
        _require(type(self.rho_mask) is int and self.rho_mask >= 0
                 and self.rho_mask == _xor_masks(
                     choice.off_port_mask for choice in self.choices
                 ), "core residual differs from its complete off-port XOR")

    @property
    def columns(self) -> tuple[int, ...]:
        return tuple(choice.column for choice in self.choices)

    @property
    def goals(self) -> tuple[int, ...]:
        return tuple(choice.goal for choice in self.choices)

    @property
    def nu_222(self) -> int:
        return sum(choice.profile == "222" for choice in self.choices)

    @property
    def core_sha256(self) -> str:
        return stable_digest({
            "schema": "u3_j1m6_core_v1",
            "problem_sha256": self.problem_sha256,
            "root_ordinal": self.root_ordinal,
            "ordinal": self.ordinal,
            "columns": list(self.columns),
            "goals": list(self.goals),
            "rho_cells": list(_mask_cells(self.rho_mask)),
        })


def _xor_masks(masks: Iterable[int]) -> int:
    output = 0
    for mask in masks:
        output ^= mask
    return output


def _validate_core(problem: J1M6Problem, core: J1M6Core) -> None:
    _require(core.problem_sha256 == problem.problem_sha256
             and core.root_ordinal == problem.root_ordinal,
             "core belongs to another root problem")
    _require(core.ordinal < transversal_count(problem),
             "core ordinal is outside the concrete transversal population")
    for domain, choice in zip(problem.port_domains, core.choices):
        _require(choice in domain.options, "core choice is absent from its port domain")


def core_at(problem: J1M6Problem, ordinal: int) -> J1M6Core:
    """Unrank one concrete core without traversing its preceding prefix."""

    total = transversal_count(problem)
    _require(type(ordinal) is int and 0 <= ordinal < total,
             "requested core ordinal is out of range")
    goal_bit, suffix_count = _suffix_counter(problem)
    rank = ordinal
    used = 0
    choices = []
    for layer, domain in enumerate(problem.port_domains):
        for option in domain.options:
            bit = goal_bit[option.goal]
            if used & bit:
                continue
            branch = suffix_count(layer + 1, used | bit)
            if rank >= branch:
                rank -= branch
                continue
            choices.append(option)
            used |= bit
            break
        else:  # pragma: no cover - guarded by the exact suffix count
            raise J1M6Error("core unranking exhausted a live suffix")
    _require(rank == 0, "core unranking left a nonzero suffix rank")
    typed = tuple(choices)
    return J1M6Core(
        problem.problem_sha256,
        problem.root_ordinal,
        ordinal,
        typed,
        _xor_masks(choice.off_port_mask for choice in typed),
    )


@dataclass(frozen=True, slots=True)
class FlexibleSolveResult:
    domain_goals: tuple[int, ...]
    rhs_mask: int
    matching_witness: tuple[int, ...] | None
    solution_count: int
    first_witness: tuple[int, ...] | None
    transitions: int
    peak_states: int

    def __post_init__(self) -> None:
        _require(type(self.domain_goals) is tuple
                 and len(set(self.domain_goals)) == len(self.domain_goals),
                 "flexible result domains are malformed")
        _require(type(self.rhs_mask) is int and self.rhs_mask >= 0
                 and type(self.solution_count) is int and self.solution_count >= 0
                 and type(self.transitions) is int and self.transitions >= 0
                 and type(self.peak_states) is int and self.peak_states >= 1,
                 "flexible result counters are malformed")
        _require((self.solution_count == 0
                  and self.matching_witness is None
                  and self.first_witness is None)
                 or (self.solution_count > 0
                     and len(self.matching_witness or ()) == len(self.domain_goals)
                     and len(self.first_witness or ()) == len(self.domain_goals)),
                 "flexible result witness status is inconsistent")


def _matching_witness(
    domains: tuple[FlexibleDomain, ...], rhs_mask: int
) -> tuple[int, ...] | None:
    """Cover every odd label by a distinct domain, using zeros elsewhere."""

    labels = _mask_cells(rhs_mask)
    if len(labels) > len(domains):
        return None
    choices: dict[tuple[int, int], int] = {}
    adjacency: dict[int, tuple[int, ...]] = {}
    for label in labels:
        bit = 1 << label
        domain_indices = []
        for index, domain in enumerate(domains):
            columns = [option.column for option in domain.options
                       if option.junk_mask == bit]
            if columns:
                domain_indices.append(index)
                choices[(label, index)] = min(columns)
        if not domain_indices:
            return None
        adjacency[label] = tuple(domain_indices)

    assignment: dict[int, int] = {}
    used: set[int] = set()
    order = tuple(sorted(labels, key=lambda label:
                         (len(adjacency[label]), label)))

    def visit(layer: int) -> bool:
        if layer == len(order):
            return True
        label = order[layer]
        for domain_index in adjacency[label]:
            if domain_index in used:
                continue
            used.add(domain_index)
            assignment[domain_index] = label
            if visit(layer + 1):
                return True
            del assignment[domain_index]
            used.remove(domain_index)
        return False

    if not visit(0):
        return None
    return tuple(
        domain.zero_option.column if index not in assignment
        else choices[(assignment[index], index)]
        for index, domain in enumerate(domains)
    )


def replay_flexible_witness(
    domains: Sequence[FlexibleDomain], rhs_mask: int, columns: Sequence[int]
) -> bool:
    """Replay a concrete flexible column tuple against its complete XOR."""

    typed = tuple(domains)
    witness = tuple(columns)
    _require(len(typed) == len(witness), "flexible witness length changed")
    parity = 0
    for domain, column in zip(typed, witness):
        by_column = {option.column: option for option in domain.options}
        _require(column in by_column,
                 "flexible witness column is absent from its goal domain")
        parity ^= by_column[column].junk_mask
    _require(parity == rhs_mask, "flexible witness has the wrong complete XOR")
    return True


def singleton_parity_problem(
    domains: Sequence[FlexibleDomain], rhs_mask: int, *, name: str
) -> ParityProblem:
    """Convert the specialized zero/singleton problem to the generic backend."""

    typed = tuple(domains)
    return ParityProblem(tuple(
        ParityDomain(domain.goal, tuple(
            ParityOption(option.column, _mask_cells(option.junk_mask))
            for option in domain.options
        )) for domain in typed), _mask_cells(rhs_mask), name)


def solve_flexible(
    domains: Sequence[FlexibleDomain], rhs_mask: int
) -> FlexibleSolveResult:
    """Test matching existence, then count every concrete XOR completion."""

    typed = tuple(domains)
    _require(len({domain.goal for domain in typed}) == len(typed),
             "flexible solver received duplicate goal domains")
    _require(type(rhs_mask) is int and rhs_mask >= 0,
             "flexible solver RHS is malformed")
    matching = _matching_witness(typed, rhs_mask)
    if matching is None:
        return FlexibleSolveResult(
            tuple(domain.goal for domain in typed), rhs_mask,
            None, 0, None, 0, 1,
        )

    suffix = [0] * (len(typed) + 1)
    for layer in range(len(typed) - 1, -1, -1):
        suffix[layer] = suffix[layer + 1] | _xor_union(
            option.junk_mask for option in typed[layer].options
        )
    states: dict[int, tuple[int, tuple[int, ...]]] = {0: (1, ())}
    transitions = 0
    peak = 1
    for layer, domain in enumerate(typed):
        output: dict[int, tuple[int, tuple[int, ...]]] = {}
        for parity, (count, witness) in states.items():
            for option in domain.options:
                transitions += 1
                new_parity = parity ^ option.junk_mask
                if (rhs_mask ^ new_parity) & ~suffix[layer + 1]:
                    continue
                new_witness = witness + (option.column,)
                if new_parity in output:
                    old_count, old_witness = output[new_parity]
                    output[new_parity] = (
                        old_count + count,
                        min(old_witness, new_witness),
                    )
                else:
                    output[new_parity] = (count, new_witness)
        states = output
        peak = max(peak, len(states))
        if not states:
            break
    count, first = states.get(rhs_mask, (0, ()))
    _require(count > 0,
             "matching theorem and exact flexible parity count disagree")
    replay_flexible_witness(typed, rhs_mask, matching)
    replay_flexible_witness(typed, rhs_mask, first)
    return FlexibleSolveResult(
        tuple(domain.goal for domain in typed), rhs_mask,
        matching, count, first, transitions, peak,
    )


def _xor_union(masks: Iterable[int]) -> int:
    output = 0
    for mask in masks:
        output |= mask
    return output


@dataclass(frozen=True, slots=True)
class J1M6SupportWitness:
    core: J1M6Core
    flexible_choices: tuple[tuple[int, int], ...]

    def __post_init__(self) -> None:
        _require(type(self.core) is J1M6Core
                 and type(self.flexible_choices) is tuple
                 and len(self.flexible_choices) == 7
                 and tuple(goal for goal, _ in self.flexible_choices)
                 == tuple(sorted(goal for goal, _ in self.flexible_choices)),
                 "J.1m6 support witness is malformed")

    @property
    def completion_columns(self) -> tuple[int, ...]:
        return self.core.columns + tuple(column for _, column in self.flexible_choices)


@dataclass(frozen=True, slots=True)
class CoreSupportResult:
    core: J1M6Core
    rejection: str | None
    flexible: FlexibleSolveResult | None
    witness: J1M6SupportWitness | None

    def __post_init__(self) -> None:
        _require((self.rejection is None and self.flexible is not None
                  and self.flexible.solution_count > 0 and self.witness is not None)
                 or (self.rejection is not None and self.witness is None),
                 "core support status is inconsistent")


def _remaining_flexible_domains(
    problem: J1M6Problem, core: J1M6Core
) -> tuple[FlexibleDomain, ...]:
    used = set(core.goals)
    return tuple(domain for domain in problem.flexible_domains
                 if domain.goal not in used)


def solve_core(problem: J1M6Problem, core: J1M6Core) -> CoreSupportResult:
    """Run the residual-weight, matching, and exact flexible-count gates."""

    _validate_core(problem, core)
    if core.rho_mask.bit_count() > 7:
        return CoreSupportResult(core, "residual_weight_above_seven", None, None)
    domains = _remaining_flexible_domains(problem, core)
    flexible = solve_flexible(domains, core.rho_mask)
    if flexible.solution_count == 0:
        return CoreSupportResult(core, "residual_matching_empty", flexible, None)
    choices = tuple(sorted(zip(
        flexible.domain_goals,
        flexible.first_witness or (),
    )))
    witness = J1M6SupportWitness(core, choices)
    replay_support_witness(problem, witness)
    return CoreSupportResult(core, None, flexible, witness)


def replay_support_witness(
    problem: J1M6Problem, witness: J1M6SupportWitness
) -> bool:
    """Replay the reduced equation and the complete 729-bit U3 target."""

    _validate_core(problem, witness.core)
    domains = _remaining_flexible_domains(problem, witness.core)
    _require(tuple(goal for goal, _ in witness.flexible_choices)
             == tuple(domain.goal for domain in domains),
             "support witness uses the wrong seven flexible goal domains")
    flexible_columns = tuple(column for _, column in witness.flexible_choices)
    replay_flexible_witness(domains, witness.core.rho_mask, flexible_columns)

    root = anchored_roots()[problem.root_ordinal]
    _require(root.root_sha256 == problem.root_sha256,
             "live root changed under a support witness")
    indices = (fixed_anchor().indices + root.seed_indices
               + witness.core.columns + flexible_columns)
    _require(len(indices) == len(set(indices)) == 23,
             "J.1m6 support witness is not a 23-column word")
    records = compile_columns()
    expansion = _xor_masks(records[index].expansion_mask for index in indices)
    _, _, target, _ = raw_dictionary()
    _require(expansion == target,
             "J.1m6 witness failed the literal 729-bit target replay")
    return True


def generic_problem_for_core(
    problem: J1M6Problem, core: J1M6Core
) -> ParityProblem:
    """Build the independent thirteen-domain arbitrary-mask control problem."""

    _validate_core(problem, core)
    selected = {choice.goal: choice for choice in core.choices}
    flexible = {domain.goal: domain for domain in problem.flexible_domains}
    domains = []
    for goal in problem.unmatched_goals:
        if goal in selected:
            choice = selected[goal]
            options = (ParityOption(
                choice.column, _mask_cells(choice.junk_mask)
            ),)
        else:
            options = tuple(ParityOption(
                option.column, _mask_cells(option.junk_mask)
            ) for option in flexible[goal].options)
        domains.append(ParityDomain(goal, options))
    return ParityProblem(
        tuple(domains),
        _mask_cells(problem.boundary_mask),
        f"j1m6_root_{problem.root_ordinal}_core_{core.ordinal}",
    )


def generic_core_reference(
    problem: J1M6Problem, core: J1M6Core
) -> ParitySolveResult:
    """Solve one fixed core with the generic complete-mask parity backend."""

    return solve_parity(generic_problem_for_core(problem, core))


def permanent_residual_lower_bound(partial_xor: int, remaining_union: int) -> int:
    """Bits outside every remaining option are permanent in all descendants."""

    _require(type(partial_xor) is int and partial_xor >= 0
             and type(remaining_union) is int and remaining_union >= 0,
             "permanent-residual lower-bound masks are malformed")
    return (partial_xor & ~remaining_union).bit_count()


@dataclass(frozen=True, slots=True)
class J1M6Shard:
    problem_sha256: str
    start: int
    stop: int

    def __post_init__(self) -> None:
        _require(_is_digest(self.problem_sha256), "shard problem digest is malformed")
        _require(type(self.start) is int and type(self.stop) is int
                 and 0 <= self.start <= self.stop,
                 "J.1m6 shard is not a half-open ordinal interval")

    @property
    def shard_sha256(self) -> str:
        return stable_digest({
            "schema": "u3_j1m6_shard_v1",
            "problem_sha256": self.problem_sha256,
            "start": self.start,
            "stop": self.stop,
        })


def make_shard(
    problem: J1M6Problem, *, start: int = 0, stop: int | None = None
) -> J1M6Shard:
    total = transversal_count(problem)
    end = total if stop is None else stop
    _require(type(start) is int and type(end) is int
             and 0 <= start <= end <= total,
             "requested shard lies outside the concrete core population")
    return J1M6Shard(problem.problem_sha256, start, end)


@dataclass(frozen=True, slots=True)
class J1M6Frontier:
    problem_sha256: str
    shard_start: int
    shard_stop: int
    next_ordinal: int
    segment_sha256: str
    exact_residual_histogram: bool
    use_permanent_prune: bool

    def __post_init__(self) -> None:
        _require(_is_digest(self.problem_sha256)
                 and _is_digest(self.segment_sha256),
                 "J.1m6 frontier digest is malformed")
        _require(type(self.shard_start) is int and type(self.shard_stop) is int
                 and type(self.next_ordinal) is int
                 and self.shard_start <= self.next_ordinal < self.shard_stop,
                 "J.1m6 frontier cursor is out of range")
        _require(type(self.exact_residual_histogram) is bool
                 and type(self.use_permanent_prune) is bool,
                 "J.1m6 frontier configuration is malformed")


@dataclass(frozen=True, slots=True)
class J1M6SolveResult:
    problem_sha256: str
    shard: J1M6Shard
    end: int
    total_core_count: int
    processed_core_count: int
    evaluated_core_count: int
    permanent_pruned_core_count: int
    residual_gate_core_count: int
    support_core_count: int
    support_word_count: int
    minimum_observed_residual_weight: int | None
    minimum_observed_core: J1M6Core | None
    residual_weight_histogram: tuple[tuple[int, int], ...]
    exact_residual_histogram: bool
    use_permanent_prune: bool
    first_support: J1M6SupportWitness | None
    transitions: int
    peak_states: int
    stop_reason: str | None

    def __post_init__(self) -> None:
        _require(_is_digest(self.problem_sha256)
                 and self.shard.problem_sha256 == self.problem_sha256,
                 "solve result belongs to another problem")
        _require(self.shard.start <= self.end <= self.shard.stop
                 and self.processed_core_count == self.end - self.shard.start,
                 "solve result coverage interval is inconsistent")
        _require(self.evaluated_core_count + self.permanent_pruned_core_count
                 == self.processed_core_count,
                 "evaluated and pruned core counts do not cover the segment")
        _require(0 <= self.support_core_count <= self.residual_gate_core_count
                 <= self.evaluated_core_count
                 and self.support_word_count >= self.support_core_count,
                 "solve result support counters are inconsistent")
        _require((self.support_core_count == 0 and self.first_support is None)
                 or (self.support_core_count > 0 and self.first_support is not None),
                 "solve result first-support status is inconsistent")
        _require(type(self.transitions) is int and self.transitions >= 0
                 and type(self.peak_states) is int and self.peak_states >= 0,
                 "solve result operational counters are malformed")
        _require(self.stop_reason in (
            None, "core_cap", "transition_cap", "state_cap", "time_cap",
        ), "solve result stop reason is unknown")
        _require((self.completed and self.stop_reason is None)
                 or (not self.completed and self.stop_reason is not None),
                 "solve result completion and stop reason disagree")
        _require(tuple(weight for weight, _ in self.residual_weight_histogram)
                 == tuple(sorted({weight for weight, _
                                  in self.residual_weight_histogram}))
                 and all(weight >= 0 and count > 0
                         for weight, count in self.residual_weight_histogram),
                 "residual-weight histogram is malformed")
        if self.exact_residual_histogram:
            _require(self.permanent_pruned_core_count == 0
                     and sum(count for _, count in self.residual_weight_histogram)
                     == self.processed_core_count,
                     "exact residual histogram omitted processed cores")

    @property
    def completed(self) -> bool:
        return self.end == self.shard.stop

    def _segment_payload(self) -> dict[str, object]:
        return {
            "schema": "u3_j1m6_segment_result_v1",
            "problem_sha256": self.problem_sha256,
            "shard_start": self.shard.start,
            "shard_stop": self.shard.stop,
            "end": self.end,
            "total_core_count": self.total_core_count,
            "processed_core_count": self.processed_core_count,
            "evaluated_core_count": self.evaluated_core_count,
            "permanent_pruned_core_count": self.permanent_pruned_core_count,
            "residual_gate_core_count": self.residual_gate_core_count,
            "support_core_count": self.support_core_count,
            "support_word_count": self.support_word_count,
            "minimum_observed_residual_weight": self.minimum_observed_residual_weight,
            "minimum_observed_core_sha256": (
                None if self.minimum_observed_core is None
                else self.minimum_observed_core.core_sha256
            ),
            "residual_weight_histogram": [list(row)
                                          for row in self.residual_weight_histogram],
            "exact_residual_histogram": self.exact_residual_histogram,
            "use_permanent_prune": self.use_permanent_prune,
            "first_support_core_sha256": (
                None if self.first_support is None
                else self.first_support.core.core_sha256
            ),
            # Transition/time counters and the reason a bounded caller stopped
            # are operational metadata.  They intentionally do not enter this
            # mathematical segment digest: a frontier replays the exact covered
            # ordinal interval without reproducing wall-clock timing.
        }

    @property
    def segment_sha256(self) -> str:
        return stable_digest(self._segment_payload())

    @property
    def frontier(self) -> J1M6Frontier | None:
        if self.completed:
            return None
        return J1M6Frontier(
            self.problem_sha256,
            self.shard.start,
            self.shard.stop,
            self.end,
            self.segment_sha256,
            self.exact_residual_histogram,
            self.use_permanent_prune,
        )


def solve_shard(
    problem: J1M6Problem,
    shard: J1M6Shard,
    *,
    max_cores: int | None = None,
    max_transitions: int | None = None,
    max_states: int | None = None,
    max_seconds: float | None = None,
    exact_residual_histogram: bool = False,
    use_permanent_prune: bool = True,
    reference_first_hit: bool = False,
) -> J1M6SolveResult:
    """Solve a deterministic core interval, optionally stopping at a prefix.

    ``max_transitions`` counts concrete nonlinear branch advances plus exact
    flexible-DP transitions.  ``max_states`` bounds the peak flexible parity
    frontier (the nonlinear traversal itself is a constant-depth stack), and
    ``max_seconds`` is checked at branch/core commit boundaries.  If any cap
    would be crossed, the current core is not committed and ``end`` remains
    its first-unvisited ordinal.
    """

    _require(type(problem) is J1M6Problem and type(shard) is J1M6Shard,
             "J.1m6 shard solver received untyped inputs")
    problem_sha256 = problem.problem_sha256
    total = transversal_count(problem)
    _require(shard.problem_sha256 == problem_sha256 and shard.stop <= total,
             "J.1m6 shard belongs to another problem or exceeds its population")
    _require(max_cores is None
             or (type(max_cores) is int and max_cores >= 0),
             "J.1m6 core cap must be null or nonnegative")
    _require(max_transitions is None
             or (type(max_transitions) is int and max_transitions >= 0),
             "J.1m6 transition cap must be null or nonnegative")
    _require(max_states is None
             or (type(max_states) is int and max_states >= 0),
             "J.1m6 state cap must be null or nonnegative")
    _require(max_seconds is None
             or (type(max_seconds) in (int, float) and max_seconds >= 0),
             "J.1m6 time cap must be null or nonnegative")
    _require(type(exact_residual_histogram) is bool
             and type(use_permanent_prune) is bool
             and type(reference_first_hit) is bool,
             "J.1m6 solver flags are malformed")
    requested_end = shard.stop if max_cores is None else min(
        shard.stop, shard.start + max_cores
    )

    goal_bit, suffix_count = _suffix_counter(problem)
    suffix_union = [0] * (len(problem.port_domains) + 1)
    for layer in range(len(problem.port_domains) - 1, -1, -1):
        suffix_union[layer] = suffix_union[layer + 1] | _xor_union(
            option.off_port_mask
            for option in problem.port_domains[layer].options
        )

    ordinal = 0
    processed = 0
    evaluated = 0
    pruned = 0
    gate = 0
    support_cores = 0
    support_words = 0
    minimum: int | None = None
    minimum_core: J1M6Core | None = None
    histogram: dict[int, int] = defaultdict(int)
    first_support: J1M6SupportWitness | None = None
    choices: list[NonlinearPortOption] = []
    transitions = 0
    peak_states = 0
    stopped = False
    stop_reason: str | None = None
    started = monotonic()

    def stop(reason: str) -> None:
        nonlocal stopped, stop_reason
        if not stopped:
            stopped = True
            stop_reason = reason

    def time_exhausted() -> bool:
        if max_seconds is not None and monotonic() - started >= max_seconds:
            stop("time_cap")
            return True
        return False

    def typed_core(core_ordinal: int, residual: int) -> J1M6Core:
        return J1M6Core(
            problem_sha256, problem.root_ordinal, core_ordinal,
            tuple(choices), residual,
        )

    def visit(layer: int, used: int, partial_xor: int) -> None:
        nonlocal ordinal, processed, evaluated, pruned, gate
        nonlocal support_cores, support_words, minimum, minimum_core, first_support
        nonlocal transitions, peak_states
        if stopped or ordinal >= requested_end:
            return
        if layer == len(problem.port_domains):
            current = ordinal
            if current < shard.start:
                ordinal += 1
                return
            if time_exhausted():
                return
            weight = partial_xor.bit_count()
            solved: CoreSupportResult | None = None
            if weight <= 7:
                core = typed_core(current, partial_xor)
                solved = solve_core(problem, core)
                flex_transitions = (0 if solved.flexible is None
                                    else solved.flexible.transitions)
                flex_peak = (0 if solved.flexible is None
                             else solved.flexible.peak_states)
                if (max_transitions is not None
                        and transitions + flex_transitions > max_transitions):
                    stop("transition_cap")
                    return
                if max_states is not None and flex_peak > max_states:
                    stop("state_cap")
                    return
                if time_exhausted():
                    return
                transitions += flex_transitions
                peak_states = max(peak_states, flex_peak)

            # Commit the core only after every per-core resource gate passes.
            ordinal += 1
            processed += 1
            evaluated += 1
            if exact_residual_histogram:
                histogram[weight] += 1
            if minimum is None or weight < minimum:
                minimum = weight
                minimum_core = typed_core(current, partial_xor)
            if solved is None:
                return
            gate += 1
            if solved.witness is None:
                return
            support_cores += 1
            support_words += solved.flexible.solution_count  # type: ignore[union-attr]
            if first_support is None:
                first_support = solved.witness
                if reference_first_hit:
                    reference = generic_core_reference(problem, solved.core)
                    _require(reference.completed
                             and reference.solution_count
                             == solved.flexible.solution_count,  # type: ignore[union-attr]
                             "specialized and generic core counts disagree")
            return

        domain = problem.port_domains[layer]
        for option in domain.options:
            bit = goal_bit[option.goal]
            if used & bit:
                continue
            next_used = used | bit
            branch_size = suffix_count(layer + 1, next_used)
            branch_start = ordinal
            branch_stop = branch_start + branch_size
            if branch_stop <= shard.start:
                ordinal = branch_stop
                continue
            if branch_start >= requested_end:
                return
            if branch_start >= shard.start:
                if time_exhausted():
                    return
                if (max_transitions is not None
                        and transitions + 1 > max_transitions):
                    stop("transition_cap")
                    return
                transitions += 1
            next_xor = partial_xor ^ option.off_port_mask
            covered = max(0, min(branch_stop, requested_end)
                          - max(branch_start, shard.start))
            if (use_permanent_prune and not exact_residual_histogram
                    and permanent_residual_lower_bound(
                        next_xor, suffix_union[layer + 1]
                    ) > 7):
                processed += covered
                pruned += covered
                ordinal = branch_stop
                if ordinal >= requested_end:
                    return
                continue
            choices.append(option)
            visit(layer + 1, next_used, next_xor)
            choices.pop()
            if stopped or ordinal >= requested_end:
                return

    if not time_exhausted():
        visit(0, 0, 0)
    end = min(ordinal, requested_end)
    if not stopped:
        end = requested_end
    _require(processed == end - shard.start,
             "J.1m6 traversal did not cover its requested ordinal segment")
    if end == shard.stop:
        stop_reason = None
    elif stop_reason is None:
        stop_reason = "core_cap"
    return J1M6SolveResult(
        problem_sha256,
        shard,
        end,
        total,
        processed,
        evaluated,
        pruned,
        gate,
        support_cores,
        support_words,
        minimum,
        minimum_core,
        tuple(sorted(histogram.items())),
        exact_residual_histogram,
        use_permanent_prune,
        first_support,
        transitions,
        peak_states,
        stop_reason,
    )


def verify_frontier(
    problem: J1M6Problem, frontier: J1M6Frontier
) -> bool:
    """Replay exactly the completed segment authenticated by a frontier."""

    _require(type(frontier) is J1M6Frontier
             and frontier.problem_sha256 == problem.problem_sha256,
             "frontier belongs to another J.1m6 problem")
    shard = make_shard(
        problem, start=frontier.shard_start, stop=frontier.shard_stop
    )
    replay = solve_shard(
        problem,
        shard,
        max_cores=frontier.next_ordinal - frontier.shard_start,
        exact_residual_histogram=frontier.exact_residual_histogram,
        use_permanent_prune=frontier.use_permanent_prune,
    )
    _require(replay.segment_sha256 == frontier.segment_sha256,
             "frontier differs from its literal completed-prefix replay")
    return True


def resume_shard(
    problem: J1M6Problem,
    frontier: J1M6Frontier,
    *,
    max_cores: int | None = None,
    max_transitions: int | None = None,
    max_states: int | None = None,
    max_seconds: float | None = None,
    verify: bool = True,
) -> J1M6SolveResult:
    """Resume at the first unvisited core ordinal of a checked frontier."""

    _require(type(verify) is bool, "frontier verification flag is malformed")
    if verify:
        verify_frontier(problem, frontier)
    remaining = make_shard(
        problem, start=frontier.next_ordinal, stop=frontier.shard_stop
    )
    return solve_shard(
        problem,
        remaining,
        max_cores=max_cores,
        max_transitions=max_transitions,
        max_states=max_states,
        max_seconds=max_seconds,
        exact_residual_histogram=frontier.exact_residual_histogram,
        use_permanent_prune=frontier.use_permanent_prune,
    )


def combine_results(
    left: J1M6SolveResult, right: J1M6SolveResult
) -> J1M6SolveResult:
    """Combine adjacent exact segments without hiding a gap or overlap."""

    _require(type(left) is J1M6SolveResult and type(right) is J1M6SolveResult,
             "result combiner requires typed segments")
    _require(left.problem_sha256 == right.problem_sha256
             and left.total_core_count == right.total_core_count,
             "adjacent segments belong to different root problems")
    _require(left.end == right.shard.start,
             "segments are not adjacent at the first-unvisited ordinal")
    _require(left.exact_residual_histogram == right.exact_residual_histogram
             and left.use_permanent_prune == right.use_permanent_prune,
             "adjacent segments used different mathematical solver modes")
    combined_shard = J1M6Shard(
        left.problem_sha256, left.shard.start, right.shard.stop
    )
    histogram: dict[int, int] = defaultdict(int)
    for weight, count in (left.residual_weight_histogram
                          + right.residual_weight_histogram):
        histogram[weight] += count
    minimum_rows = [
        (result.minimum_observed_residual_weight,
         result.minimum_observed_core)
        for result in (left, right)
        if result.minimum_observed_residual_weight is not None
    ]
    if minimum_rows:
        minimum, minimum_core = min(
            minimum_rows,
            key=lambda row: (row[0], row[1].ordinal if row[1] is not None else -1),
        )
    else:
        minimum, minimum_core = None, None
    end = right.end
    stop_reason = None if end == combined_shard.stop else right.stop_reason
    return J1M6SolveResult(
        left.problem_sha256,
        combined_shard,
        end,
        left.total_core_count,
        left.processed_core_count + right.processed_core_count,
        left.evaluated_core_count + right.evaluated_core_count,
        left.permanent_pruned_core_count + right.permanent_pruned_core_count,
        left.residual_gate_core_count + right.residual_gate_core_count,
        left.support_core_count + right.support_core_count,
        left.support_word_count + right.support_word_count,
        minimum,
        minimum_core,
        tuple(sorted(histogram.items())),
        left.exact_residual_histogram,
        left.use_permanent_prune,
        left.first_support if left.first_support is not None else right.first_support,
        left.transitions + right.transitions,
        max(left.peak_states, right.peak_states),
        stop_reason,
    )


# ---------------------------------------------------------------------------
# Reusable six-port residual traversal
# ---------------------------------------------------------------------------


def _accepted_residual_weights(
    residual_threshold: int,
    accepted_weights: Sequence[int] | None,
) -> tuple[int, ...]:
    """Normalize the exact leaf weights retained by a residual traversal."""

    _require(type(residual_threshold) is int and residual_threshold >= 0,
             "six-port residual threshold must be a nonnegative integer")
    if accepted_weights is None:
        return tuple(range(residual_threshold + 1))
    typed = tuple(accepted_weights)
    _require(all(type(weight) is int
                 and 0 <= weight <= residual_threshold for weight in typed),
             "accepted residual weights lie outside the threshold")
    _require(typed == tuple(sorted(set(typed))),
             "accepted residual weights are not canonical")
    return typed


@dataclass(frozen=True, slots=True)
class SixPortResidualFrontier:
    """First-unvisited core for one replayable residual-threshold segment."""

    problem_sha256: str
    shard_start: int
    shard_stop: int
    next_ordinal: int
    residual_threshold: int
    accepted_weights: tuple[int, ...]
    use_permanent_prune: bool
    segment_sha256: str

    def __post_init__(self) -> None:
        _require(_is_digest(self.problem_sha256)
                 and _is_digest(self.segment_sha256),
                 "six-port residual frontier digest is malformed")
        _require(type(self.shard_start) is int
                 and type(self.shard_stop) is int
                 and type(self.next_ordinal) is int
                 and self.shard_start <= self.next_ordinal < self.shard_stop,
                 "six-port residual frontier cursor is out of range")
        normalized = _accepted_residual_weights(
            self.residual_threshold, self.accepted_weights,
        )
        _require(normalized == self.accepted_weights,
                 "six-port residual frontier weights changed")
        _require(type(self.use_permanent_prune) is bool,
                 "six-port residual frontier prune flag is malformed")


@dataclass(frozen=True, slots=True)
class SixPortResidualResult:
    """Exact coverage ledger and retained concrete leaves of a traversal.

    Every item of ``emitted_cores`` is one concrete six-column transversal,
    hence has concrete multiplicity one.  Compression by residual mask or
    structural signature belongs downstream; this record deliberately keeps
    core ordinals, goal pins, columns, profiles, and off-port masks lossless.
    """

    problem_sha256: str
    shard: J1M6Shard
    end: int
    total_core_count: int
    residual_threshold: int
    accepted_weights: tuple[int, ...]
    use_permanent_prune: bool
    processed_core_count: int
    visited_leaf_count: int
    permanent_pruned_core_count: int
    emitted_core_count: int
    emitted_cores: tuple[J1M6Core, ...]
    visited_residual_weight_histogram: tuple[tuple[int, int], ...]
    minimum_visited_residual_weight: int | None
    transitions: int
    stop_reason: str | None

    def __post_init__(self) -> None:
        _require(_is_digest(self.problem_sha256)
                 and self.shard.problem_sha256 == self.problem_sha256,
                 "six-port residual result belongs to another problem")
        _require(self.shard.start <= self.end <= self.shard.stop
                 and self.processed_core_count == self.end - self.shard.start,
                 "six-port residual coverage interval is inconsistent")
        _require(type(self.total_core_count) is int
                 and self.shard.stop <= self.total_core_count,
                 "six-port residual total population is malformed")
        normalized = _accepted_residual_weights(
            self.residual_threshold, self.accepted_weights,
        )
        _require(normalized == self.accepted_weights
                 and type(self.use_permanent_prune) is bool,
                 "six-port residual configuration is malformed")
        _require(type(self.visited_leaf_count) is int
                 and type(self.permanent_pruned_core_count) is int
                 and self.visited_leaf_count >= 0
                 and self.permanent_pruned_core_count >= 0
                 and self.visited_leaf_count
                 + self.permanent_pruned_core_count
                 == self.processed_core_count,
                 "visited and pruned populations do not cover the segment")
        _require(type(self.emitted_core_count) is int
                 and self.emitted_core_count == len(self.emitted_cores)
                 and self.emitted_core_count <= self.visited_leaf_count,
                 "six-port emitted-core count is inconsistent")
        _require(all(type(core) is J1M6Core
                     and core.problem_sha256 == self.problem_sha256
                     and core.root_ordinal
                     == self.emitted_cores[0].root_ordinal
                     for core in self.emitted_cores)
                 if self.emitted_cores else True,
                 "six-port emitted cores are untyped or cross-root")
        ordinals = tuple(core.ordinal for core in self.emitted_cores)
        _require(ordinals == tuple(sorted(set(ordinals)))
                 and all(self.shard.start <= ordinal < self.end
                         for ordinal in ordinals),
                 "six-port emitted core ordinals are not a covered subsequence")
        _require(all(core.rho_mask.bit_count() in self.accepted_weights
                     and core.rho_mask.bit_count() <= self.residual_threshold
                     for core in self.emitted_cores),
                 "six-port traversal emitted a residual outside its filter")
        histogram = self.visited_residual_weight_histogram
        _require(tuple(weight for weight, _ in histogram)
                 == tuple(sorted({weight for weight, _ in histogram}))
                 and all(type(weight) is int and weight >= 0
                         and type(count) is int and count > 0
                         for weight, count in histogram)
                 and sum(count for _, count in histogram)
                 == self.visited_leaf_count,
                 "six-port visited residual histogram is malformed")
        observed = None if not histogram else min(weight for weight, _ in histogram)
        _require(self.minimum_visited_residual_weight == observed,
                 "six-port minimum visited residual is inconsistent")
        _require(type(self.transitions) is int and self.transitions >= 0,
                 "six-port transition count is malformed")
        _require(self.stop_reason in (
            None, "core_cap", "transition_cap", "emitted_cap", "time_cap",
        ), "six-port residual stop reason is unknown")
        _require((self.completed and self.stop_reason is None)
                 or (not self.completed and self.stop_reason is not None),
                 "six-port completion and stop reason disagree")

    @property
    def completed(self) -> bool:
        return self.end == self.shard.stop

    def _segment_payload(self) -> dict[str, object]:
        return {
            "schema": "u3_six_port_residual_segment_v1",
            "problem_sha256": self.problem_sha256,
            "shard_start": self.shard.start,
            "shard_stop": self.shard.stop,
            "end": self.end,
            "total_core_count": self.total_core_count,
            "residual_threshold": self.residual_threshold,
            "accepted_weights": list(self.accepted_weights),
            "use_permanent_prune": self.use_permanent_prune,
            "processed_core_count": self.processed_core_count,
            "visited_leaf_count": self.visited_leaf_count,
            "permanent_pruned_core_count": self.permanent_pruned_core_count,
            "emitted_core_count": self.emitted_core_count,
            "emitted_core_sha256": [core.core_sha256
                                     for core in self.emitted_cores],
            "visited_residual_weight_histogram": [
                list(row) for row in self.visited_residual_weight_histogram
            ],
            "minimum_visited_residual_weight": (
                self.minimum_visited_residual_weight
            ),
            # Resource caps, transition counts, and wall-clock behavior are
            # operational metadata and do not change the mathematical prefix.
        }

    @property
    def segment_sha256(self) -> str:
        return stable_digest(self._segment_payload())

    @property
    def frontier(self) -> SixPortResidualFrontier | None:
        if self.completed:
            return None
        return SixPortResidualFrontier(
            self.problem_sha256,
            self.shard.start,
            self.shard.stop,
            self.end,
            self.residual_threshold,
            self.accepted_weights,
            self.use_permanent_prune,
            self.segment_sha256,
        )


def traverse_six_port_cores(
    problem: J1M6Problem,
    shard: J1M6Shard,
    *,
    residual_threshold: int,
    accepted_weights: Sequence[int] | None = None,
    max_cores: int | None = None,
    max_transitions: int | None = None,
    max_emitted: int | None = None,
    max_seconds: float | None = None,
    use_permanent_prune: bool = True,
) -> SixPortResidualResult:
    """Traverse canonical six-port cores and retain selected low residuals.

    The permanent-bit test uses only complete *off-port* masks.  A pruned
    subtree contributes its exact collision-aware suffix population without
    materializing its leaves.  A core is the atomic commit unit: if a cap is
    reached at an emitted leaf, neither that leaf nor its counters enter the
    result and the frontier points back to its ordinal.
    """

    _require(type(problem) is J1M6Problem and type(shard) is J1M6Shard,
             "six-port traversal received untyped inputs")
    problem_sha256 = problem.problem_sha256
    total = transversal_count(problem)
    _require(shard.problem_sha256 == problem_sha256 and shard.stop <= total,
             "six-port shard belongs to another problem or exceeds population")
    weights = _accepted_residual_weights(residual_threshold, accepted_weights)
    _require(max_cores is None
             or (type(max_cores) is int and max_cores >= 0),
             "six-port core cap must be null or nonnegative")
    _require(max_transitions is None
             or (type(max_transitions) is int and max_transitions >= 0),
             "six-port transition cap must be null or nonnegative")
    _require(max_emitted is None
             or (type(max_emitted) is int and max_emitted >= 0),
             "six-port emitted-core cap must be null or nonnegative")
    _require(max_seconds is None
             or (type(max_seconds) in (int, float) and max_seconds >= 0),
             "six-port time cap must be null or nonnegative")
    _require(type(use_permanent_prune) is bool,
             "six-port permanent-prune flag is malformed")
    requested_end = shard.stop if max_cores is None else min(
        shard.stop, shard.start + max_cores
    )

    goal_bit, suffix_count = _suffix_counter(problem)
    suffix_union = [0] * (len(problem.port_domains) + 1)
    for layer in range(len(problem.port_domains) - 1, -1, -1):
        suffix_union[layer] = suffix_union[layer + 1] | _xor_union(
            option.off_port_mask
            for option in problem.port_domains[layer].options
        )

    ordinal = 0
    processed = 0
    visited = 0
    pruned = 0
    emitted: list[J1M6Core] = []
    histogram: dict[int, int] = defaultdict(int)
    choices: list[NonlinearPortOption] = []
    transitions = 0
    stopped = False
    stop_reason: str | None = None
    started = monotonic()

    def stop(reason: str) -> None:
        nonlocal stopped, stop_reason
        if not stopped:
            stopped = True
            stop_reason = reason

    def time_exhausted() -> bool:
        if max_seconds is not None and monotonic() - started >= max_seconds:
            stop("time_cap")
            return True
        return False

    def visit(layer: int, used: int, partial_xor: int) -> None:
        nonlocal ordinal, processed, visited, pruned, transitions
        if stopped or ordinal >= requested_end:
            return
        if layer == len(problem.port_domains):
            current = ordinal
            if current < shard.start:
                ordinal += 1
                return
            if time_exhausted():
                return
            weight = partial_xor.bit_count()
            retain = weight in weights
            if retain and max_emitted is not None and len(emitted) >= max_emitted:
                stop("emitted_cap")
                return
            core = None
            if retain:
                core = J1M6Core(
                    problem_sha256,
                    problem.root_ordinal,
                    current,
                    tuple(choices),
                    partial_xor,
                )

            # Atomic leaf commit: all resource gates above have passed.
            ordinal += 1
            processed += 1
            visited += 1
            histogram[weight] += 1
            if core is not None:
                emitted.append(core)
            return

        domain = problem.port_domains[layer]
        for option in domain.options:
            bit = goal_bit[option.goal]
            if used & bit:
                continue
            next_used = used | bit
            branch_size = suffix_count(layer + 1, next_used)
            branch_start = ordinal
            branch_stop = branch_start + branch_size
            if branch_stop <= shard.start:
                ordinal = branch_stop
                continue
            if branch_start >= requested_end:
                return
            next_xor = partial_xor ^ option.off_port_mask
            covered = max(0, min(branch_stop, requested_end)
                          - max(branch_start, shard.start))
            # A branch crossing the left shard boundary can itself be the
            # first committed (pruned) population.  Apply operational caps
            # before that commit, not merely when ``branch_start`` already
            # lies inside the interval.
            if covered:
                if time_exhausted():
                    return
                if (max_transitions is not None
                        and transitions + 1 > max_transitions):
                    stop("transition_cap")
                    return
                transitions += 1
            if (use_permanent_prune
                    and permanent_residual_lower_bound(
                        next_xor, suffix_union[layer + 1]
                    ) > residual_threshold):
                processed += covered
                pruned += covered
                ordinal = branch_stop
                if ordinal >= requested_end:
                    return
                continue
            choices.append(option)
            visit(layer + 1, next_used, next_xor)
            choices.pop()
            if stopped or ordinal >= requested_end:
                return

    # Let the canonical traversal skip to a nonzero shard start before its
    # first time check.  Stopping before that skip would produce an ordinal
    # outside the half-open shard rather than its first unvisited core.
    if requested_end == shard.start:
        ordinal = shard.start
    else:
        visit(0, 0, 0)
    # ``processed`` is the authoritative contiguous coverage ledger.  During
    # an operational stop the traversal cursor may already name a containing
    # branch boundary beyond a nonzero shard start; no core in that branch was
    # committed.  Deriving ``end`` from committed population preserves the
    # exact first-unvisited ordinal.
    end = shard.start + processed if stopped else requested_end
    _require(processed == end - shard.start,
             "six-port traversal did not cover its ordinal segment")
    if end == shard.stop:
        stop_reason = None
    elif stop_reason is None:
        stop_reason = "core_cap"
    histogram_rows = tuple(sorted(histogram.items()))
    minimum = None if not histogram_rows else min(
        weight for weight, _ in histogram_rows
    )
    return SixPortResidualResult(
        problem_sha256,
        shard,
        end,
        total,
        residual_threshold,
        weights,
        use_permanent_prune,
        processed,
        visited,
        pruned,
        len(emitted),
        tuple(emitted),
        histogram_rows,
        minimum,
        transitions,
        stop_reason,
    )


def brute_force_residual_cores(
    problem: J1M6Problem,
    shard: J1M6Shard,
    *,
    residual_threshold: int,
    accepted_weights: Sequence[int] | None = None,
) -> tuple[J1M6Core, ...]:
    """Independent ordinal-unranking control for a bounded core interval."""

    _require(type(problem) is J1M6Problem and type(shard) is J1M6Shard
             and shard.problem_sha256 == problem.problem_sha256
             and shard.stop <= transversal_count(problem),
             "brute residual control received a foreign shard")
    weights = _accepted_residual_weights(residual_threshold, accepted_weights)
    return tuple(
        core for ordinal in range(shard.start, shard.stop)
        for core in (core_at(problem, ordinal),)
        if core.rho_mask.bit_count() in weights
    )


def verify_six_port_frontier(
    problem: J1M6Problem, frontier: SixPortResidualFrontier
) -> bool:
    """Replay the exact mathematical prefix bound into a residual frontier."""

    _require(type(frontier) is SixPortResidualFrontier
             and frontier.problem_sha256 == problem.problem_sha256,
             "six-port residual frontier belongs to another problem")
    shard = make_shard(
        problem, start=frontier.shard_start, stop=frontier.shard_stop
    )
    replay = traverse_six_port_cores(
        problem,
        shard,
        residual_threshold=frontier.residual_threshold,
        accepted_weights=frontier.accepted_weights,
        max_cores=frontier.next_ordinal - frontier.shard_start,
        use_permanent_prune=frontier.use_permanent_prune,
    )
    _require(replay.segment_sha256 == frontier.segment_sha256,
             "six-port frontier differs from its completed-prefix replay")
    return True


def verify_six_port_result(
    problem: J1M6Problem, result: SixPortResidualResult
) -> bool:
    """Replay a covered segment and every retained concrete core literally."""

    _require(type(result) is SixPortResidualResult
             and result.problem_sha256 == problem.problem_sha256,
             "six-port residual result belongs to another problem")
    for core in result.emitted_cores:
        _validate_core(problem, core)
        _require(core_at(problem, core.ordinal).core_sha256 == core.core_sha256,
                 "emitted core differs from canonical ordinal unranking")
    replay = traverse_six_port_cores(
        problem,
        result.shard,
        residual_threshold=result.residual_threshold,
        accepted_weights=result.accepted_weights,
        max_cores=result.end - result.shard.start,
        use_permanent_prune=result.use_permanent_prune,
    )
    _require(replay.segment_sha256 == result.segment_sha256,
             "six-port result differs from its literal segment replay")
    return True


def resume_six_port_traversal(
    problem: J1M6Problem,
    frontier: SixPortResidualFrontier,
    *,
    max_cores: int | None = None,
    max_transitions: int | None = None,
    max_emitted: int | None = None,
    max_seconds: float | None = None,
    verify: bool = True,
) -> SixPortResidualResult:
    """Resume the first unvisited core of a checked residual frontier."""

    _require(type(verify) is bool,
             "six-port frontier verification flag is malformed")
    if verify:
        verify_six_port_frontier(problem, frontier)
    remaining = make_shard(
        problem, start=frontier.next_ordinal, stop=frontier.shard_stop
    )
    return traverse_six_port_cores(
        problem,
        remaining,
        residual_threshold=frontier.residual_threshold,
        accepted_weights=frontier.accepted_weights,
        max_cores=max_cores,
        max_transitions=max_transitions,
        max_emitted=max_emitted,
        max_seconds=max_seconds,
        use_permanent_prune=frontier.use_permanent_prune,
    )


def combine_six_port_results(
    left: SixPortResidualResult,
    right: SixPortResidualResult,
) -> SixPortResidualResult:
    """Combine adjacent residual segments, rejecting any mode drift."""

    _require(type(left) is SixPortResidualResult
             and type(right) is SixPortResidualResult,
             "six-port combiner requires typed results")
    _require(left.problem_sha256 == right.problem_sha256
             and left.total_core_count == right.total_core_count,
             "six-port segments belong to different problems")
    _require(left.end == right.shard.start,
             "six-port segments have a gap or overlap")
    _require(left.residual_threshold == right.residual_threshold
             and left.accepted_weights == right.accepted_weights
             and left.use_permanent_prune == right.use_permanent_prune,
             "six-port segments used different mathematical modes")
    histogram: dict[int, int] = defaultdict(int)
    for weight, count in (left.visited_residual_weight_histogram
                          + right.visited_residual_weight_histogram):
        histogram[weight] += count
    rows = tuple(sorted(histogram.items()))
    minimum = None if not rows else min(weight for weight, _ in rows)
    shard = J1M6Shard(
        left.problem_sha256, left.shard.start, right.shard.stop
    )
    end = right.end
    return SixPortResidualResult(
        left.problem_sha256,
        shard,
        end,
        left.total_core_count,
        left.residual_threshold,
        left.accepted_weights,
        left.use_permanent_prune,
        left.processed_core_count + right.processed_core_count,
        left.visited_leaf_count + right.visited_leaf_count,
        left.permanent_pruned_core_count
        + right.permanent_pruned_core_count,
        left.emitted_core_count + right.emitted_core_count,
        left.emitted_cores + right.emitted_cores,
        rows,
        minimum,
        left.transitions + right.transitions,
        None if end == shard.stop else right.stop_reason,
    )


__all__ = [
    "CoreSupportResult", "FlexibleDomain", "FlexibleOption",
    "FlexibleSolveResult", "J1M6Core", "J1M6Error", "J1M6Frontier",
    "J1M6Problem", "J1M6Shard", "J1M6SolveResult", "J1M6SupportWitness",
    "NONLINEAR_PROFILES", "NonlinearPortDomain", "NonlinearPortOption",
    "SixPortResidualFrontier", "SixPortResidualResult",
    "brute_force_residual_cores", "combine_results",
    "combine_six_port_results", "core_at", "generic_core_reference",
    "generic_problem_for_core",
    "make_shard", "permanent_residual_lower_bound", "problem_from_root",
    "replay_flexible_witness", "replay_support_witness", "resume_shard",
    "singleton_parity_problem", "solve_core", "solve_flexible", "solve_shard",
    "transversal_count", "traverse_six_port_cores", "verify_frontier",
    "verify_six_port_frontier", "verify_six_port_result",
    "resume_six_port_traversal",
]
