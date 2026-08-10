"""Canonical branch descriptors and the exact ``q_goal = 0`` U3 compiler.

The compiler in this module deliberately stops at the mathematical branch
boundary.  It gives a deterministic tree containing every word in a declared
goal-clean incidence stratum, but it does not claim that a bounded traversal
has exhausted that tree.  ``u3_completion`` owns bounded traversal and its
replayable frontier.
"""

from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache
import hashlib
import json
from typing import Iterable, Sequence

from gadget_universe import pop


SEARCH_MODES = ("clean-complete", "clean-signable", "gf2-complete")
MODE_PROOF_SCOPE = {
    "clean-complete": "clean_q_goal_zero_locus",
    "clean-signable": "clean_signable_q_goal_zero_locus",
    "gf2-complete": "gf2_q_goal_zero_locus",
}
BRANCH_SCHEMA_VERSION = 1
MAX_BRANCH_WEIGHT = 64


class U3BranchError(ValueError):
    """A branch descriptor, domain, state, or cursor component is malformed."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise U3BranchError(message)


def _canonical_json(value: object) -> bytes:
    return json.dumps(
        value, sort_keys=True, separators=(",", ":"), ensure_ascii=True
    ).encode("ascii")


def stable_digest(value: object) -> str:
    """Return a deterministic SHA-256 digest for a JSON-shaped value."""

    return hashlib.sha256(_canonical_json(value)).hexdigest()


@lru_cache(maxsize=1)
def search_dictionary_digest() -> str:
    """Bind branch/replay data to the exact ordered expansion dictionary."""

    from u3_search import dictionary

    _, masks, goal, naive = dictionary()
    digest = hashlib.sha256(b"u3-cap2-search-dictionary-v1\0")
    digest.update(goal.to_bytes(92, "little"))
    digest.update(len(masks).to_bytes(4, "little"))
    for mask in masks:
        digest.update(mask.to_bytes(92, "little"))
    for index in naive:
        digest.update(index.to_bytes(4, "little"))
    return digest.hexdigest()


@lru_cache(maxsize=1)
def branch_compiler_digest() -> str:
    """Bind results to the declared q_goal=0 traversal semantics."""

    return stable_digest({
        "kind": "u3_q_goal_zero_branch_compiler",
        "schema_version": BRANCH_SCHEMA_VERSION,
        "dictionary_sha256": search_dictionary_digest(),
        "goal_order": "least_uncovered_goal_first",
        "goal_choice_order": "canonical_dictionary_index",
        "zero_goal_order": "strictly_increasing_dictionary_index",
        "candidate_repetition": "forbidden",
    })


@dataclass(frozen=True)
class BranchSpec:
    """One scalar U3 incidence branch with an explicitly scoped search mode."""

    weight: int
    z: int
    u: int
    s: int
    q_goal: int
    mode: str
    target: str = "phi"

    def __post_init__(self) -> None:
        values = (self.weight, self.z, self.u, self.s, self.q_goal)
        _require(
            all(type(value) is int for value in values),
            "branch scalar fields must be exact integers",
        )
        _require(0 <= self.weight <= MAX_BRANCH_WEIGHT, "branch weight is out of bounds")
        _require(all(value >= 0 for value in values[1:]), "branch counts must be nonnegative")
        _require(self.mode in SEARCH_MODES, "unknown U3 search mode")
        _require(self.target == "phi", "the branch compiler currently orients only Phi_3")
        _require(self.z + self.u + self.s == self.weight, "branch counts do not sum to weight")
        _require(
            self.s - self.z == 27 - self.weight + 2 * self.q_goal,
            "branch counts violate the exact goal-incidence identity",
        )
        if self.mode != "gf2-complete":
            _require(self.q_goal == 0, "clean modes require q_goal=0")

    @property
    def proof_scope(self) -> str:
        return MODE_PROOF_SCOPE[self.mode]

    @property
    def branch_id(self) -> str:
        payload = self.to_data(include_id=False)
        short = stable_digest(payload)[:16]
        return (
            f"u3-q{self.q_goal}-w{self.weight}-z{self.z}-u{self.u}-s{self.s}-"
            f"{self.mode}-{short}"
        )

    def to_data(self, *, include_id: bool = True) -> dict[str, object]:
        data: dict[str, object] = {
            "schema_version": BRANCH_SCHEMA_VERSION,
            "kind": "u3_incidence_branch",
            "target": self.target,
            "weight": self.weight,
            # Compatibility alias: this is presentation slot count, not a
            # certified tensor-rank equality.
            "rank": self.weight,
            "rank_field_status": "version_1_compatibility_alias_for_weight",
            "z": self.z,
            "u": self.u,
            "s": self.s,
            "q_goal": self.q_goal,
            "mode": self.mode,
            "proof_scope": self.proof_scope,
        }
        if include_id:
            data["branch_id"] = self.branch_id
        return data


def q_goal_zero_strata(weight: int, mode: str) -> tuple[BranchSpec, ...]:
    """Compile every feasible scalar ``q_goal=0`` stratum at one weight."""

    _require(type(weight) is int, "weight must be an exact integer")
    _require(mode in SEARCH_MODES, "unknown U3 search mode")
    output: list[BranchSpec] = []
    # s = z + 27 - r and u = 2r - 27 - 2z.
    for z in range(max(0, weight - 14) + 1):
        s = z + 27 - weight
        u = 2 * weight - 27 - 2 * z
        if s < 0 or u < 0:
            continue
        output.append(BranchSpec(weight, z, u, s, 0, mode))
    return tuple(output)


def tight_q_goal_zero_branch(
    *, weight: int = 23, z: int = 0, mode: str = "clean-complete"
) -> BranchSpec:
    """Return one exact q_goal=0 stratum, including the familiar tight row."""

    _require(type(z) is int and z >= 0, "z must be a nonnegative exact integer")
    s = z + 27 - weight
    u = 2 * weight - 27 - 2 * z
    return BranchSpec(weight, z, u, s, 0, mode)


def scalar_inventory(weight: int, mode: str = "gf2-complete") -> tuple[BranchSpec, ...]:
    """Return every feasible scalar inventory at one weight.

    For q_goal>0 these records are inventory rows, not replayable positional
    branch descriptors.  A complete dirty/global search must additionally
    bind the 27 goal multiplicities and seed-pair multigraph.
    """

    _require(type(weight) is int and 0 <= weight <= MAX_BRANCH_WEIGHT,
             "weight is out of bounds")
    _require(mode == "gf2-complete" or mode in SEARCH_MODES,
             "unknown U3 search mode")
    output: list[BranchSpec] = []
    for q_goal in range(max(0, weight - 14) + 1):
        for z in range(max(0, weight - 14 - q_goal) + 1):
            s = z + 27 - weight + 2 * q_goal
            u = 2 * weight - 27 - 2 * z - 2 * q_goal
            if s < 0 or u < 0:
                continue
            if mode != "gf2-complete" and q_goal:
                continue
            output.append(BranchSpec(weight, z, u, s, q_goal, mode))
    return tuple(output)


@dataclass(frozen=True)
class GoalIncidenceIndex:
    """Canonical candidate families indexed by exact Phi_3 goal pins."""

    goal_coordinates: tuple[int, ...]
    zero_goal: tuple[int, ...]
    one_goal: tuple[tuple[int, ...], ...]
    two_goal: tuple[tuple[tuple[int, ...], ...], ...]

    @property
    def goal_count(self) -> int:
        return len(self.goal_coordinates)


@lru_cache(maxsize=1)
def goal_incidence_index() -> GoalIncidenceIndex:
    """Compile the full dictionary's zero/one/two-goal lookup tables."""

    from u3_search import dictionary

    _, masks, goal, _ = dictionary()
    coordinates = tuple(index for index in range(729) if (goal >> index) & 1)
    _require(len(coordinates) == 27, "Phi_3 no longer has 27 goal coordinates")
    ordinal = {coordinate: index for index, coordinate in enumerate(coordinates)}
    zero: list[int] = []
    one: list[list[int]] = [[] for _ in coordinates]
    two: list[list[list[int]]] = [
        [[] for _ in coordinates] for _ in coordinates
    ]
    buckets = [0, 0, 0]
    for candidate, mask in enumerate(masks):
        pins_mask = mask & goal
        count = pop(pins_mask)
        _require(count <= 2, "cap-two U3 column has more than two goal pins")
        buckets[count] += 1
        pins: list[int] = []
        while pins_mask:
            bit = pins_mask & -pins_mask
            pins.append(ordinal[bit.bit_length() - 1])
            pins_mask ^= bit
        if count == 0:
            zero.append(candidate)
        elif count == 1:
            one[pins[0]].append(candidate)
        else:
            first, second = pins
            if first > second:
                first, second = second, first
            two[first][second].append(candidate)
            two[second][first].append(candidate)
    _require(tuple(buckets) == (72_441, 17_685, 999),
             "compiled goal incidence buckets changed")
    return GoalIncidenceIndex(
        coordinates,
        tuple(zero),
        tuple(tuple(values) for values in one),
        tuple(tuple(tuple(values) for values in row) for row in two),
    )


def canonical_candidate_domain(indices: Iterable[int] | None) -> tuple[int, ...]:
    """Validate a deterministic candidate domain; ``None`` is the full chart."""

    if indices is None:
        return tuple(range(91_125))
    try:
        values = tuple(indices)
    except TypeError as exc:
        raise U3BranchError("candidate domain must be a bounded iterable") from exc
    _require(len(values) <= 91_125, "candidate domain exceeds the U3 dictionary")
    _require(all(type(value) is int for value in values),
             "candidate domain indices must be exact integers")
    _require(values == tuple(sorted(set(values))),
             "candidate domain must be sorted and duplicate-free")
    _require(all(0 <= value < 91_125 for value in values),
             "candidate domain index is outside the U3 dictionary")
    return values


def candidate_domain_digest(indices: Sequence[int]) -> str:
    """Bind a search shard to its exact ordered candidate domain."""

    values = canonical_candidate_domain(indices)
    return stable_digest({
        "kind": "u3_candidate_domain",
        "dictionary_sha256": search_dictionary_digest(),
        "indices": list(values),
    })


@dataclass(frozen=True)
class PartialBranchState:
    """Compact exact state for one node of the q_goal=0 decision tree."""

    selected: tuple[int, ...]
    uncovered_goals: int
    remaining_z: int
    remaining_u: int
    remaining_s: int
    residual: int
    multiplicities: tuple[tuple[int, int], ...]
    last_zero_index: int = -1

    @property
    def remaining_weight(self) -> int:
        return self.remaining_z + self.remaining_u + self.remaining_s

    @property
    def terminal(self) -> bool:
        return self.remaining_weight == 0 and self.uncovered_goals == 0

    @property
    def multiplicity_map(self) -> dict[int, int]:
        return dict(self.multiplicities)


class QGoalZeroCompiler:
    """Compile the exact deterministic tree for one q_goal=0 branch.

    Goal coverage is unique: at each node the least uncovered goal is covered
    by either one one-goal column or one two-goal column.  After all goals are
    covered, zero-goal columns are selected in increasing dictionary order.
    Consequently every support in the declared domain appears exactly once.
    """

    def __init__(
        self,
        spec: BranchSpec,
        candidate_indices: Iterable[int] | None = None,
    ) -> None:
        _require(type(spec) is BranchSpec, "q_goal=0 compiler requires BranchSpec")
        _require(spec.q_goal == 0, "q_goal=0 compiler cannot compile q_goal>0")
        self.spec = spec
        self.candidate_indices = canonical_candidate_domain(candidate_indices)
        self.candidate_set = frozenset(self.candidate_indices)
        self.domain_sha256 = candidate_domain_digest(self.candidate_indices)
        self.domain_scope = (
            "full_u3_dictionary"
            if len(self.candidate_indices) == 91_125
            else "caller_restricted_candidate_domain"
        )
        index = goal_incidence_index()
        self.goal_coordinates = index.goal_coordinates
        domain = self.candidate_set
        self.zero_goal = tuple(value for value in index.zero_goal if value in domain)
        self.one_goal = tuple(
            tuple(value for value in row if value in domain) for row in index.one_goal
        )
        self.two_goal = tuple(tuple(
            tuple(value for value in cell if value in domain) for cell in row
        ) for row in index.two_goal)
        from u3_search import dictionary

        _, masks, goal, _ = dictionary()
        self.masks = masks
        self.goal = goal

    def root(self) -> PartialBranchState:
        return PartialBranchState(
            (),
            (1 << 27) - 1,
            self.spec.z,
            self.spec.u,
            self.spec.s,
            self.goal,
            (),
            -1,
        )

    def choices(self, state: PartialBranchState) -> tuple[int, ...]:
        """Return all legal next columns in canonical dictionary order."""

        self.validate_state(state)
        if state.terminal:
            return ()
        if state.uncovered_goals:
            bit = state.uncovered_goals & -state.uncovered_goals
            first = bit.bit_length() - 1
            choices: list[int] = []
            if state.remaining_u:
                choices.extend(self.one_goal[first])
            if state.remaining_s:
                remaining = state.uncovered_goals ^ bit
                while remaining:
                    other_bit = remaining & -remaining
                    other = other_bit.bit_length() - 1
                    choices.extend(self.two_goal[first][other])
                    remaining ^= other_bit
            return tuple(sorted(choices))
        if state.remaining_z:
            return tuple(value for value in self.zero_goal if value > state.last_zero_index)
        return ()

    def apply(self, state: PartialBranchState, candidate: int) -> PartialBranchState:
        """Apply one canonical choice and return the exact child state."""

        choices = self.choices(state)
        _require(type(candidate) is int and candidate in choices,
                 "candidate is not a legal next branch choice")
        mask = self.masks[candidate]
        goal_part = mask & self.goal
        bucket = pop(goal_part)
        uncovered = state.uncovered_goals
        remaining_z, remaining_u, remaining_s = (
            state.remaining_z, state.remaining_u, state.remaining_s
        )
        last_zero = state.last_zero_index
        if bucket == 0:
            _require(not uncovered and remaining_z > 0,
                     "zero-goal choice occurred before goal coverage completed")
            remaining_z -= 1
            last_zero = candidate
        else:
            _require(uncovered != 0, "goal column selected after goal coverage completed")
            ordinals = []
            for ordinal, coordinate in enumerate(self.goal_coordinates):
                if (goal_part >> coordinate) & 1:
                    ordinals.append(ordinal)
            pin_bits = sum(1 << value for value in ordinals)
            _require(pin_bits & uncovered == pin_bits,
                     "goal column overlaps an already covered goal")
            first = (uncovered & -uncovered).bit_length() - 1
            _require(first in ordinals, "choice does not cover the least uncovered goal")
            uncovered ^= pin_bits
            if bucket == 1:
                _require(remaining_u > 0, "one-goal quota is exhausted")
                remaining_u -= 1
            else:
                _require(bucket == 2 and remaining_s > 0,
                         "two-goal quota is exhausted")
                remaining_s -= 1

        counts = state.multiplicity_map
        value = mask
        while value:
            bit = value & -value
            coordinate = bit.bit_length() - 1
            counts[coordinate] = counts.get(coordinate, 0) + 1
            value ^= bit
        child = PartialBranchState(
            state.selected + (candidate,),
            uncovered,
            remaining_z,
            remaining_u,
            remaining_s,
            state.residual ^ mask,
            tuple(sorted(counts.items())),
            last_zero,
        )
        self.validate_state(child)
        return child

    def replay(self, selected: Sequence[int]) -> PartialBranchState:
        """Rebuild a state from its canonical path, rejecting any drift."""

        _require(type(selected) in (tuple, list), "branch path must be a sequence")
        _require(len(selected) <= self.spec.weight, "branch path exceeds its weight")
        state = self.root()
        for candidate in selected:
            _require(type(candidate) is int, "branch path indices must be exact integers")
            state = self.apply(state, candidate)
        return state

    def validate_state(self, state: PartialBranchState) -> None:
        _require(type(state) is PartialBranchState,
                 "compiler state requires the exact frozen state type")
        _require(len(state.selected) + state.remaining_weight == self.spec.weight,
                 "partial branch weight accounting changed")
        _require(pop(state.uncovered_goals) == state.remaining_u + 2 * state.remaining_s,
                 "partial branch uncovered-goal accounting changed")
        _require(state.uncovered_goals >> 27 == 0,
                 "partial branch contains a non-goal bit")
        _require(all(type(index) is int and index in self.candidate_set
                     for index in state.selected),
                 "partial branch contains an out-of-domain candidate")
        _require(len(state.selected) == len(set(state.selected)),
                 "partial branch repeats a candidate")
        _require(all(type(coordinate) is int and type(count) is int
                     and 0 <= coordinate < 729 and count > 0
                     for coordinate, count in state.multiplicities),
                 "partial branch multiplicity storage is malformed")
        _require(tuple(sorted(dict(state.multiplicities).items())) == state.multiplicities,
                 "partial branch multiplicities are noncanonical")

    def domain_data(self) -> dict[str, object]:
        return {
            "scope": self.domain_scope,
            "candidate_count": len(self.candidate_indices),
            "candidate_domain_sha256": self.domain_sha256,
            "dictionary_sha256": search_dictionary_digest(),
            "branch_compiler_sha256": branch_compiler_digest(),
            "closure_oracle_used": False,
            "full_dictionary": self.domain_scope == "full_u3_dictionary",
        }


__all__ = [
    "BRANCH_SCHEMA_VERSION",
    "MODE_PROOF_SCOPE",
    "SEARCH_MODES",
    "BranchSpec",
    "GoalIncidenceIndex",
    "PartialBranchState",
    "QGoalZeroCompiler",
    "U3BranchError",
    "candidate_domain_digest",
    "branch_compiler_digest",
    "canonical_candidate_domain",
    "goal_incidence_index",
    "q_goal_zero_strata",
    "scalar_inventory",
    "search_dictionary_digest",
    "stable_digest",
    "tight_q_goal_zero_branch",
]
