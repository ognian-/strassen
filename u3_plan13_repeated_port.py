#!/usr/bin/env python3
"""Exact repeated-port compiler for Plan 13's ``J.1m8-RP`` family.

The unordered three-term port is oriented once, at its least concrete
column.  A concrete six-port core therefore supplies the base term and the
other two terms are found by a two-sided radius-ten self join.  Core
aggregation is used only to make the residual traversal cheap: every
concrete preimage is reconstructed before base-column eligibility is tested.

The production candidate route is a root/port bit-parallel overlap index.
Literal scanning and subset postings are independent bounded controls.  The
conditional threshold-18 pass records only the exact distance-twelve teacher
shell and never turns it into support evidence.
"""

from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import dataclass
from functools import lru_cache
from itertools import combinations
from math import ceil
from typing import Iterable, Iterator, Sequence

from u3_anchor import AnchoredRoot, anchored_roots, fixed_anchor
from u3_branch import stable_digest
from u3_compiler import compile_columns, raw_dictionary
from u3_core_coefficients import compile_word_coefficient_problem
from u3_j1m6 import (
    J1M6Core,
    J1M6Problem,
    NonlinearPortDomain,
    NonlinearPortOption,
    problem_from_root,
    replay_flexible_witness,
)
from u3_j1m8_factors import FiveFlexibleFactor, five_flexible_factor
from u3_plan11_coefficients import (
    plan11_coefficient_outcome,
    run_plan11_coefficient_routes,
)
from u3_plan11_core import (
    Plan11CoreBucket,
    Plan11CoreCensus,
    aggregate_six_port_cores,
)


PLAN13_RADIUS = 10
PLAN13_SUPPORT_THRESHOLD = 16
PLAN13_SUPPORT_WEIGHTS = (8, 10, 12, 14, 16)
PLAN13_DIAGNOSTIC_RADIUS = 12
PLAN13_DIAGNOSTIC_THRESHOLD = 18
PLAN13_DIAGNOSTIC_WEIGHTS = (8, 10, 12, 14, 16, 18)
PLAN13_DISTANCE_BANDS = (0, 2, 4, 6, 8, 10)
PLAN13_OPTION_SIZES = (2, 6)
PLAN13_FLEXIBLE_WEIGHTS = (0, 2, 4)


class Plan13RepeatedPortError(ValueError):
    """A theorem input, literal index, core, or completion is malformed."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise Plan13RepeatedPortError(message)


def _mask_cells(mask: int) -> tuple[int, ...]:
    _require(type(mask) is int and mask >= 0, "mask is malformed")
    output = []
    while mask:
        bit = mask & -mask
        output.append(bit.bit_length() - 1)
        mask ^= bit
    return tuple(output)


def repeated_port_overlap_floor(
    residual_weight: int,
    candidate_size: int,
    *,
    radius: int = PLAN13_RADIUS,
) -> int:
    """Return the exact overlap floor for ``|rho XOR a| <= radius``."""

    _require(
        type(residual_weight) is int and residual_weight >= 0
        and type(candidate_size) is int and candidate_size >= 0
        and type(radius) is int and radius >= 0,
        "overlap-floor coordinates are malformed",
    )
    return max(0, ceil((residual_weight + candidate_size - radius) / 2))


def threshold_is_complete(
    residual_weight: int,
    *,
    radius: int = PLAN13_RADIUS,
    maximum_candidate_size: int = 6,
) -> bool:
    """Whether a residual band can still meet the declared Hamming ball."""

    _require(
        type(residual_weight) is int and residual_weight >= 0
        and type(radius) is int and radius >= 0
        and type(maximum_candidate_size) is int
        and maximum_candidate_size >= 0,
        "threshold coordinates are malformed",
    )
    return residual_weight - maximum_candidate_size <= radius


def pair_size_ceiling(first_size: int, second_size: int) -> int:
    _require(first_size in PLAN13_OPTION_SIZES
             and second_size in PLAN13_OPTION_SIZES,
             "pair sizes are outside the nonlinear catalog")
    return first_size + second_size + max(PLAN13_FLEXIBLE_WEIGHTS)


def verify_two_sided_equation(
    rho_mask: int,
    first_mask: int,
    second_mask: int,
    flexible_mask: int,
) -> tuple[int, int]:
    """Verify one closed equation and return both necessary distances."""

    masks = (rho_mask, first_mask, second_mask, flexible_mask)
    _require(all(type(mask) is int and mask >= 0 for mask in masks)
             and rho_mask.bit_count() % 2 == 0
             and first_mask.bit_count() in PLAN13_OPTION_SIZES
             and second_mask.bit_count() in PLAN13_OPTION_SIZES
             and flexible_mask.bit_count() in PLAN13_FLEXIBLE_WEIGHTS,
             "two-sided equation violates its parity/size contract")
    _require(rho_mask ^ first_mask ^ second_mask ^ flexible_mask == 0,
             "two-sided equation does not close")
    distances = (
        (rho_mask ^ first_mask).bit_count(),
        (rho_mask ^ second_mask).bit_count(),
    )
    _require(max(distances) <= PLAN13_RADIUS,
             "closed equation escaped the radius-ten theorem")
    return distances


def _candidate_key(option: NonlinearPortOption) -> tuple[int, int]:
    return option.goal, option.column


class RootPortIncidenceIndex:
    """Ephemeral bitsets over one literal physical-port domain."""

    __slots__ = (
        "root_ordinal", "problem_sha256", "port_index", "port_cell",
        "options", "_universe", "_by_goal", "_by_size", "_by_cell",
        "_greater_than",
    )

    def __init__(
        self,
        problem: J1M6Problem,
        port_index: int,
    ) -> None:
        _require(type(problem) is J1M6Problem
                 and type(port_index) is int
                 and 0 <= port_index < len(problem.port_domains),
                 "port index needs a canonical root problem")
        domain = problem.port_domains[port_index]
        options = tuple(sorted(domain.options, key=_candidate_key))
        _require(len({option.column for option in options}) == len(options),
                 "same-port index repeats a concrete column")
        self.root_ordinal = problem.root_ordinal
        self.problem_sha256 = problem.problem_sha256
        self.port_index = port_index
        self.port_cell = domain.port_cell
        self.options = options
        self._universe = (1 << len(options)) - 1
        by_goal: dict[int, int] = defaultdict(int)
        by_size: dict[int, int] = defaultdict(int)
        by_cell: dict[int, int] = defaultdict(int)
        for identifier, option in enumerate(options):
            bit = 1 << identifier
            by_goal[option.goal] |= bit
            by_size[option.off_port_mask.bit_count()] |= bit
            for cell in _mask_cells(option.off_port_mask):
                by_cell[cell] |= bit
        self._by_goal = dict(by_goal)
        self._by_size = dict(by_size)
        self._by_cell = dict(by_cell)
        bases = {option.column for option in options}
        self._greater_than = {
            base: sum(1 << identifier for identifier, option in enumerate(options)
                      if option.column > base)
            for base in bases
        }

    def decode(self, bitset: int) -> tuple[NonlinearPortOption, ...]:
        _require(type(bitset) is int and bitset >= 0
                 and not bitset & ~self._universe,
                 "candidate bitset escaped its root/port catalog")
        output = []
        while bitset:
            bit = bitset & -bitset
            output.append(self.options[bit.bit_length() - 1])
            bitset ^= bit
        return tuple(output)

    def eligible_bits(
        self,
        used_goals: Sequence[int],
        base_column: int,
        core_columns: Sequence[int],
    ) -> int:
        used = tuple(used_goals)
        _require(used == tuple(sorted(set(used))) and len(used) == 6
                 and base_column in self._greater_than,
                 "candidate eligibility key is malformed")
        bits = self._greater_than[base_column]
        for goal in used:
            bits &= ~self._by_goal.get(goal, 0)
        columns = set(core_columns)
        for identifier, option in enumerate(self.options):
            if option.column in columns:
                bits &= ~(1 << identifier)
        return bits

    @staticmethod
    def _at_least(planes: Sequence[int], threshold: int, universe: int) -> int:
        """Compare small bit-sliced counters with thresholds zero through six."""

        _require(type(threshold) is int and 0 <= threshold <= 6,
                 "overlap threshold is outside the option size")
        if threshold == 0:
            return universe
        p0, p1, p2, p3, p4 = tuple(planes) + (0,) * (5 - len(planes))
        if threshold == 1:
            return p0 | p1 | p2 | p3 | p4
        if threshold == 2:
            return p1 | p2 | p3 | p4
        if threshold == 3:
            return p2 | p3 | p4 | (p1 & p0)
        if threshold == 4:
            return p2 | p3 | p4
        if threshold == 5:
            return p3 | p4 | (p2 & (p1 | p0))
        return p3 | p4 | (p2 & p1)

    def query_bitset(
        self,
        used_goals: Sequence[int],
        rho_mask: int,
        base_column: int,
        core_columns: Sequence[int],
        *,
        radius: int = PLAN13_RADIUS,
    ) -> tuple[NonlinearPortOption, ...]:
        """Production Hamming query using bit-sliced overlap counters."""

        eligible = self.eligible_bits(used_goals, base_column, core_columns)
        planes = [0, 0, 0, 0, 0]
        for cell in _mask_cells(rho_mask):
            carry = self._by_cell.get(cell, 0) & eligible
            index = 0
            while carry:
                next_carry = planes[index] & carry
                planes[index] ^= carry
                carry = next_carry
                index += 1
        selected = 0
        weight = rho_mask.bit_count()
        for size in PLAN13_OPTION_SIZES:
            floor = repeated_port_overlap_floor(weight, size, radius=radius)
            if floor <= min(weight, size):
                selected |= (
                    eligible & self._by_size.get(size, 0)
                    & self._at_least(planes, floor, eligible)
                )
        output = self.decode(selected)
        _require(all((rho_mask ^ option.off_port_mask).bit_count() <= radius
                     for option in output),
                 "bitset route admitted a false candidate")
        return output

    def query_direct(
        self,
        used_goals: Sequence[int],
        rho_mask: int,
        base_column: int,
        core_columns: Sequence[int],
        *,
        radius: int = PLAN13_RADIUS,
    ) -> tuple[NonlinearPortOption, ...]:
        eligible = self.eligible_bits(used_goals, base_column, core_columns)
        return tuple(
            option for identifier, option in enumerate(self.options)
            if eligible & (1 << identifier)
            and (rho_mask ^ option.off_port_mask).bit_count() <= radius
        )

    def query_subset(
        self,
        used_goals: Sequence[int],
        rho_mask: int,
        base_column: int,
        core_columns: Sequence[int],
        *,
        radius: int = PLAN13_RADIUS,
    ) -> tuple[NonlinearPortOption, ...]:
        """Independent subset-posting route, deduplicated by dense ID."""

        eligible = self.eligible_bits(used_goals, base_column, core_columns)
        cells = _mask_cells(rho_mask)
        selected = 0
        for size in PLAN13_OPTION_SIZES:
            floor = repeated_port_overlap_floor(len(cells), size, radius=radius)
            universe = eligible & self._by_size.get(size, 0)
            if floor > min(size, len(cells)):
                continue
            if floor == 0:
                selected |= universe
                continue
            for subset in combinations(cells, floor):
                hits = universe
                for cell in subset:
                    hits &= self._by_cell.get(cell, 0)
                    if not hits:
                        break
                selected |= hits
        output = self.decode(selected)
        _require(all((rho_mask ^ option.off_port_mask).bit_count() <= radius
                     for option in output),
                 "subset route admitted a false candidate")
        return output

    @property
    def index_sha256(self) -> str:
        return stable_digest({
            "schema": "plan13_root_port_incidence_index_v1",
            "root_ordinal": self.root_ordinal,
            "problem_sha256": self.problem_sha256,
            "port_index": self.port_index,
            "port_cell": self.port_cell,
            "options": [option.to_data() for option in self.options],
        })


@lru_cache(maxsize=4096)
def root_port_incidence_index(
    root_ordinal: int,
    port_index: int,
) -> RootPortIncidenceIndex:
    roots = anchored_roots()
    _require(type(root_ordinal) is int and 0 <= root_ordinal < len(roots),
             "index root is out of range")
    return RootPortIncidenceIndex(
        problem_from_root(roots[root_ordinal]), port_index,
    )


def _suffix_counter(problem: J1M6Problem):
    goal_bit = {
        goal: 1 << index for index, goal in enumerate(problem.unmatched_goals)
    }

    @lru_cache(maxsize=None)
    def count(layer: int, used: int) -> int:
        if layer == len(problem.port_domains):
            return 1
        return sum(
            count(layer + 1, used | goal_bit[option.goal])
            for option in problem.port_domains[layer].options
            if not used & goal_bit[option.goal]
        )

    return goal_bit, count


@lru_cache(maxsize=7_633)
def _problem_sha256(root_ordinal: int) -> str:
    return problem_from_root(anchored_roots()[root_ordinal]).problem_sha256


def _first_core(problem: J1M6Problem, bucket: Plan11CoreBucket) -> J1M6Core:
    choices = []
    for domain, column in zip(problem.port_domains, bucket.first_columns):
        option = next((item for item in domain.options if item.column == column), None)
        _require(option is not None, "bucket first column left its port domain")
        choices.append(option)
    core = J1M6Core(
        bucket.problem_sha256, problem.root_ordinal, bucket.first_ordinal,
        tuple(choices), bucket.rho_mask,
    )
    _require(bucket.matches(core), "bucket first core did not replay")
    return core


def iter_bucket_cores_lossless(
    problem: J1M6Problem,
    bucket: Plan11CoreBucket,
) -> Iterator[J1M6Core]:
    """Expand every concrete bucket preimage without the Plan-11 band guard."""

    _require(type(problem) is J1M6Problem
             and type(bucket) is Plan11CoreBucket
             and bucket.problem_sha256 == _problem_sha256(
                 problem.root_ordinal
             ),
             "bucket cursor received a foreign source")
    if bucket.multiplicity == 1:
        yield _first_core(problem, bucket)
        return
    goal_bit, suffix_count = _suffix_counter(problem)
    choices: list[NonlinearPortOption] = []
    emitted = 0

    def visit(layer: int, used: int, ordinal: int, rho: int) -> Iterator[J1M6Core]:
        nonlocal emitted
        if layer == 6:
            if rho == bucket.rho_mask:
                core = J1M6Core(
                    bucket.problem_sha256, problem.root_ordinal, ordinal,
                    tuple(choices), rho,
                )
                if bucket.matches(core):
                    emitted += 1
                    yield core
            return
        running = ordinal
        for option in problem.port_domains[layer].options:
            bit = goal_bit[option.goal]
            if used & bit:
                continue
            branch = suffix_count(layer + 1, used | bit)
            if (option.goal in bucket.used_goals
                    and option.profile == bucket.profiles[layer]):
                choices.append(option)
                yield from visit(
                    layer + 1, used | bit, running,
                    rho ^ option.off_port_mask,
                )
                choices.pop()
            running += branch

    yield from visit(0, 0, 0, 0)
    _require(emitted == bucket.multiplicity,
             "lossless bucket cursor changed concrete multiplicity")


def iter_census_cores_lossless(
    problem: J1M6Problem,
    census: Plan11CoreCensus,
) -> Iterator[J1M6Core]:
    _require(census.problem_sha256 == problem.problem_sha256
             and census.complete_root,
             "core expansion needs a complete matching census")
    emitted = 0
    for bucket in census.buckets:
        for core in iter_bucket_cores_lossless(problem, bucket):
            emitted += 1
            yield core
    _require(emitted == census.retained_core_count,
             "census expansion lost a concrete core")


def base_free_orientation_control(
    problem: J1M6Problem,
    port_index: int,
    fixed_other_choices: Sequence[NonlinearPortOption],
) -> dict[str, object]:
    """Compare base-free triples with the least-base production relation.

    This deliberately ignores the Hamming radius.  It tests the quotient
    itself even when the scientifically active radius-ten incidence is empty.
    Five choices at the other ports are fixed; all unordered, distinct-goal
    triples at ``port_index`` are then enumerated directly and independently
    re-enumerated by choosing the least column as a core base.
    """

    _require(type(problem) is J1M6Problem
             and type(port_index) is int and 0 <= port_index < 6,
             "base-free control needs a canonical port slice")
    other = tuple(fixed_other_choices)
    expected_ports = tuple(
        domain.port_cell for index, domain in enumerate(problem.port_domains)
        if index != port_index
    )
    _require(len(other) == 5
             and tuple(choice.port_cell for choice in other) == expected_ports
             and len({choice.goal for choice in other}) == 5,
             "base-free control has malformed fixed margins")
    forbidden = {choice.goal for choice in other}
    domain = problem.port_domains[port_index]
    available = tuple(option for option in domain.options
                      if option.goal not in forbidden)
    base_free = {
        tuple(sorted((first.column, second.column, third.column)))
        for first, second, third in combinations(available, 3)
        if len({first.goal, second.goal, third.goal}) == 3
    }
    index = root_port_incidence_index(problem.root_ordinal, port_index)
    oriented = set()
    other_by_port = {choice.port_cell: choice for choice in other}
    for base in available:
        choices = tuple(
            base if layer == port_index
            else other_by_port[port_domain.port_cell]
            for layer, port_domain in enumerate(problem.port_domains)
        )
        if len({choice.goal for choice in choices}) != 6:
            continue
        used = tuple(sorted(choice.goal for choice in choices))
        columns = tuple(choice.column for choice in choices)
        eligible = index.decode(index.eligible_bits(
            used, base.column, columns,
        ))
        for first, second in combinations(eligible, 2):
            if first.goal == second.goal:
                continue
            triple = tuple(sorted(
                (base.column, first.column, second.column)
            ))
            _require(triple[0] == base.column,
                     "oriented control admitted a nonleast base")
            oriented.add(triple)
    _require(oriented == base_free,
             "least-column orientation differs from base-free triples")
    payload = {
        "schema": "plan13_base_free_orientation_control_v1",
        "root_ordinal": problem.root_ordinal,
        "problem_sha256": problem.problem_sha256,
        "port_index": port_index,
        "physical_port": domain.port_cell,
        "fixed_columns": [choice.column for choice in other],
        "triple_count": len(base_free),
        "triples_sha256": stable_digest({
            "triples": [list(row) for row in sorted(base_free)],
        }),
    }
    payload["control_sha256"] = stable_digest(payload)
    return payload


def _witness_payload(
    root_ordinal: int,
    core: J1M6Core,
    port_index: int,
    candidate: NonlinearPortOption,
) -> dict[str, object]:
    base = core.choices[port_index]
    return {
        "schema": "plan13_literal_incidence_witness_v1",
        "root_ordinal": root_ordinal,
        "problem_sha256": core.problem_sha256,
        "core_ordinal": core.ordinal,
        "core_sha256": core.core_sha256,
        "core_columns": list(core.columns),
        "used_goals": list(sorted(core.goals)),
        "distinguished_port": base.port_cell,
        "base_goal": base.goal,
        "base_column": base.column,
        "base_profile": base.profile,
        "rho_cells": list(_mask_cells(core.rho_mask)),
        "candidate": candidate.to_data(),
        "candidate_off_port_cells": list(_mask_cells(candidate.off_port_mask)),
        "distance": (core.rho_mask ^ candidate.off_port_mask).bit_count(),
        "overlap": (core.rho_mask & candidate.off_port_mask).bit_count(),
    }


def incidence_witness(
    root_ordinal: int,
    core: J1M6Core,
    port_index: int,
    candidate: NonlinearPortOption,
):
    """Construct the persisted witness type without creating an import cycle."""

    from plan13_records import Plan13IncidenceWitness

    payload = _witness_payload(root_ordinal, core, port_index, candidate)
    base = core.choices[port_index]
    return Plan13IncidenceWitness(
        core.ordinal, core.columns, tuple(sorted(core.goals)), base.port_cell,
        base.goal, base.column, base.profile, core.rho_mask,
        candidate.goal, candidate.column, candidate.profile,
        candidate.off_port_mask, payload["distance"], payload["overlap"],
        stable_digest(payload),
    )


def replay_incidence_witness(root_ordinal: int, witness: object) -> bool:
    """Rebuild a persisted distance witness from live literal domains."""

    from plan13_records import Plan13IncidenceWitness
    from u3_j1m6 import core_at

    _require(type(witness) is Plan13IncidenceWitness,
             "incidence replay needs a typed witness")
    problem = problem_from_root(anchored_roots()[root_ordinal])
    core = core_at(problem, witness.core_ordinal)
    _require(core.columns == witness.core_columns
             and tuple(sorted(core.goals)) == witness.used_goals
             and core.rho_mask == witness.rho_mask,
             "incidence core address did not replay")
    port_index = next((index for index, domain in enumerate(problem.port_domains)
                       if domain.port_cell == witness.distinguished_port), None)
    _require(port_index is not None, "incidence port left the root boundary")
    base = core.choices[port_index]
    _require((base.goal, base.column, base.profile)
             == (witness.base_goal, witness.base_column, witness.base_profile),
             "incidence base did not replay")
    candidate = next((option for option in problem.port_domains[port_index].options
                      if option.column == witness.candidate_column), None)
    _require(candidate is not None
             and (candidate.goal, candidate.profile, candidate.off_port_mask)
             == (witness.candidate_goal, witness.candidate_profile,
                 witness.candidate_off_port_mask)
             and candidate.goal not in set(core.goals)
             and candidate.column > base.column,
             "incidence candidate did not replay")
    payload = _witness_payload(root_ordinal, core, port_index, candidate)
    _require(stable_digest(payload) == witness.witness_sha256
             and payload["distance"] == witness.distance
             and payload["overlap"] == witness.overlap,
             "incidence digest or metric changed")
    return True


@dataclass(frozen=True, slots=True)
class Plan13SupportWord:
    word: tuple[int, ...]
    root_ordinal: int
    core_ordinal: int
    distinguished_port: int
    triple_columns: tuple[int, int, int]
    flexible_columns: tuple[int, ...]
    support_word_sha256: str
    coefficient_outcome: str

    @property
    def word_sha256(self) -> str:
        return self.support_word_sha256

    def to_data(self) -> dict[str, object]:
        return {
            "schema": "plan13_support_word_v1",
            "word": list(self.word),
            "root_ordinal": self.root_ordinal,
            "core_ordinal": self.core_ordinal,
            "distinguished_port": self.distinguished_port,
            "triple_columns": list(self.triple_columns),
            "flexible_columns": list(self.flexible_columns),
            "support_word_sha256": self.support_word_sha256,
            "coefficient_outcome": self.coefficient_outcome,
        }


def _iter_flexible_witnesses(
    factor: FiveFlexibleFactor,
    syndrome: int,
) -> Iterator[tuple[int, ...]]:
    coefficient = factor.query(syndrome)
    if coefficient is None:
        return
    suffix_union = [0] * 6
    for layer in range(4, -1, -1):
        union = 0
        for option in factor.domains[layer].options:
            union |= option.junk_mask
        suffix_union[layer] = suffix_union[layer + 1] | union
    emitted = 0

    def visit(layer: int, parity: int, columns: tuple[int, ...]):
        nonlocal emitted
        if layer == 5:
            if parity == syndrome:
                emitted += 1
                yield columns
            return
        for option in factor.domains[layer].options:
            next_parity = parity ^ option.junk_mask
            if (syndrome ^ next_parity) & ~suffix_union[layer + 1]:
                continue
            yield from visit(layer + 1, next_parity,
                             columns + (option.column,))

    yield from visit(0, 0, ())
    _require(emitted == coefficient.solution_count,
             "flexible cursor disagrees with its exact coefficient")


def _support_word(
    problem: J1M6Problem,
    core: J1M6Core,
    port_index: int,
    first: NonlinearPortOption,
    second: NonlinearPortOption,
    flexible_columns: tuple[int, ...],
) -> tuple[int, ...]:
    indices = (
        fixed_anchor().indices + problem.seed_indices + core.columns
        + (first.column, second.column) + flexible_columns
    )
    word = tuple(sorted(indices))
    _require(len(word) == len(set(word)) == 23,
             "repeated-port completion is not a 23-column word")
    records = compile_columns()
    expansion = 0
    for column in word:
        expansion ^= records[column].expansion_mask
    _, _, target, _ = raw_dictionary()
    _require(expansion == target,
             "repeated-port completion failed all-729 GF(2) replay")
    return word


@dataclass(frozen=True, slots=True)
class RootRepeatedPortReport:
    root_ordinal: int
    problem_sha256: str
    catalog_sha256: str
    census_sha256: str
    report_sha256: str
    complete_root: bool
    total_core_count: int
    processed_core_count: int
    permanent_pruned_core_count: int
    visited_leaf_count: int
    retained_core_count: int
    oriented_concrete_count: int
    source_bucket_count: int
    shadow_count: int
    residual_weight_histogram: tuple[tuple[int, int], ...]
    weight_nu222_histogram: tuple[tuple[int, int, int], ...]
    port_oriented_histogram: tuple[tuple[int, int], ...]
    radius10_enumerator: tuple[int, int, int, int, int, int]
    radius10_shadow_incidence_count: int
    radius10_concrete_incidence_count: int
    distance_histogram: tuple[tuple[int, int, int], ...]
    overlap_histogram: tuple[tuple[int, int, str, int, str, int, int, int, int], ...]
    minimum_distance: int | None
    minimum_witness: object | None
    candidate_pair_count: int
    pair_size_compatible_count: int
    pair_xor_low_band_count: int
    flexible_reachable_count: int
    GF2_support_word_count: int
    support_replay_count: int
    first_support_word_sha256: str | None
    coefficient_attempt_count: int
    coefficient_positive_count: int
    coefficient_negative_count: int
    coefficient_unknown_count: int
    coefficient_complete: bool
    downstream_complete: bool
    core_transitions: int
    index_query_count: int
    supports: tuple[Plan13SupportWord, ...]
    index_sha256: str

    @property
    def transitions(self) -> int:
        return self.core_transitions


@dataclass(frozen=True, slots=True)
class RootRepeatedPortDiagnosticReport:
    root_ordinal: int
    problem_sha256: str
    catalog_sha256: str
    diagnostic_report_sha256: str
    report_sha256: str
    complete_root: bool
    total_core_count: int
    processed_core_count: int
    permanent_pruned_core_count: int
    visited_leaf_count: int
    retained_core_count: int
    oriented_concrete_count: int
    residual_weight_histogram: tuple[tuple[int, int], ...]
    distance12_shadow_incidence_count: int
    distance12_concrete_incidence_count: int
    radius12_shell_histogram: tuple[tuple[int, int, str, int, str, int, int, int], ...]
    first_distance12_witness: object | None
    core_transitions: int
    index_query_count: int
    diagnostic_complete: bool
    distance12_teachers: tuple[object, ...]

    @property
    def transitions(self) -> int:
        return self.core_transitions


def _catalog_sha256(root_ordinal: int) -> str:
    from plan13_records import same_port_catalog_sha256
    return same_port_catalog_sha256(root_ordinal)


def _candidate_index_sha256(problem: J1M6Problem) -> str:
    return stable_digest({
        "schema": "plan13_root_all_port_indices_v1",
        "root_ordinal": problem.root_ordinal,
        "problem_sha256": problem.problem_sha256,
        "ports": [root_port_incidence_index(
            problem.root_ordinal, index,
        ).index_sha256 for index in range(6)],
    })


def _minimum_key(
    distance: int,
    core: J1M6Core,
    port_index: int,
    candidate: NonlinearPortOption,
) -> tuple[int, int, int, int, int]:
    return (distance, core.ordinal, core.choices[port_index].port_cell,
            candidate.goal, candidate.column)


def _coefficient_outcome(problem: J1M6Problem, word: tuple[int, ...]) -> str:
    coefficient = compile_word_coefficient_problem(
        problem.seed_indices, word, require_support=True,
    )
    routes = run_plan11_coefficient_routes(coefficient)
    return plan11_coefficient_outcome(routes)


def _support_report(
    root_ordinal: int,
    *,
    verify_routes: bool,
) -> RootRepeatedPortReport:
    problem = problem_from_root(anchored_roots()[root_ordinal])
    census = aggregate_six_port_cores(
        problem, residual_threshold=PLAN13_SUPPORT_THRESHOLD,
        accepted_weights=PLAN13_SUPPORT_WEIGHTS,
    )
    distance_counts: Counter[int] = Counter()
    overlap: Counter[tuple[int, int, str, int, str, int, int]] = Counter()
    radius = Counter()
    pairs = compatible = low_band = reachable = 0
    replay_count = 0
    support_by_word: dict[tuple[int, ...], Plan13SupportWord] = {}
    minimum_key = None
    minimum_witness = None
    oriented = 0
    queries = 0

    for core in iter_census_cores_lossless(problem, census):
        used = tuple(sorted(core.goals))
        used_set = set(used)
        for port_index, base in enumerate(core.choices):
            oriented += 1
            queries += 1
            index = root_port_incidence_index(root_ordinal, port_index)
            candidates = index.query_bitset(
                used, core.rho_mask, base.column, core.columns,
            )
            # Independent subset postings are intentionally a bounded
            # control: a weight-16/floor-6 query can enumerate 8,008
            # subsets, so replaying it for every campaign source would turn
            # a verifier into the dominant search algorithm.
            if verify_routes and oriented <= 24:
                direct = index.query_direct(
                    used, core.rho_mask, base.column, core.columns,
                )
                subset = index.query_subset(
                    used, core.rho_mask, base.column, core.columns,
                )
                _require(candidates == direct == subset,
                         "three repeated-port candidate routes disagree")

            # The full eligible scan owns the exact distance minimum and
            # histogram; the bitset result owns the radius-ten join.
            eligible_bits = index.eligible_bits(
                used, base.column, core.columns,
            )
            for candidate_id, candidate in enumerate(index.options):
                if not eligible_bits & (1 << candidate_id):
                    continue
                distance = (core.rho_mask ^ candidate.off_port_mask).bit_count()
                distance_counts[distance] += 1
                key = _minimum_key(distance, core, port_index, candidate)
                if minimum_key is None or key < minimum_key:
                    minimum_key = key
                    minimum_witness = incidence_witness(
                        root_ordinal, core, port_index, candidate,
                    )
            for candidate in candidates:
                distance = (core.rho_mask ^ candidate.off_port_mask).bit_count()
                intersection = (core.rho_mask & candidate.off_port_mask).bit_count()
                radius[distance] += 1
                overlap[(base.port_cell, core.rho_mask.bit_count(), base.profile,
                         candidate.off_port_mask.bit_count(), candidate.profile,
                         distance, intersection)] += 1

            for first, second in combinations(candidates, 2):
                if first.goal == second.goal:
                    continue
                pairs += 1
                if core.rho_mask.bit_count() > pair_size_ceiling(
                    first.off_port_mask.bit_count(),
                    second.off_port_mask.bit_count(),
                ):
                    continue
                compatible += 1
                syndrome = (
                    core.rho_mask ^ first.off_port_mask ^ second.off_port_mask
                )
                if syndrome.bit_count() not in PLAN13_FLEXIBLE_WEIGHTS:
                    continue
                low_band += 1
                remaining = tuple(goal for goal in problem.unmatched_goals
                                  if goal not in used_set
                                  and goal not in (first.goal, second.goal))
                _require(len(remaining) == 5,
                         "pair did not leave five flexible goals")
                factor = five_flexible_factor(problem, remaining)
                coefficient = factor.query(syndrome)
                if coefficient is None:
                    continue
                reachable += 1
                for flexible_columns in _iter_flexible_witnesses(
                    factor, syndrome,
                ):
                    replay_flexible_witness(
                        factor.domains, syndrome, flexible_columns,
                    )
                    word = _support_word(
                        problem, core, port_index, first, second,
                        flexible_columns,
                    )
                    replay_count += 1
                    if word in support_by_word:
                        continue
                    outcome = _coefficient_outcome(problem, word)
                    triple = tuple(sorted(
                        (base.column, first.column, second.column)
                    ))
                    _require(triple[0] == base.column,
                             "support triple lost least-column orientation")
                    digest = stable_digest({
                        "schema": "plan13_literal_support_word_v1",
                        "word": list(word),
                    })
                    support_by_word[word] = Plan13SupportWord(
                        word, root_ordinal, core.ordinal, base.port_cell,
                        triple, flexible_columns, digest, outcome,
                    )

    supports = tuple(support_by_word[word] for word in sorted(support_by_word))
    outcomes = Counter(item.coefficient_outcome for item in supports)
    if minimum_witness is not None:
        replay_incidence_witness(root_ordinal, minimum_witness)
    distance_histogram = tuple(
        (distance, count, count)
        for distance, count in sorted(distance_counts.items())
    )
    overlap_histogram = tuple(
        (*key, count, count) for key, count in sorted(overlap.items())
    )
    payload = {
        "schema": "plan13_root_repeated_port_report_v1",
        "root_ordinal": root_ordinal,
        "problem_sha256": problem.problem_sha256,
        "catalog_sha256": _catalog_sha256(root_ordinal),
        "census_sha256": census.census_sha256,
        "retained_core_count": census.retained_core_count,
        "oriented_concrete_count": oriented,
        "distance_histogram": [list(row) for row in distance_histogram],
        "overlap_histogram": [list(row) for row in overlap_histogram],
        "minimum_witness_sha256": (
            None if minimum_witness is None else minimum_witness.witness_sha256
        ),
        "candidate_pair_count": pairs,
        "pair_size_compatible_count": compatible,
        "pair_xor_low_band_count": low_band,
        "flexible_reachable_count": reachable,
        "support_word_sha256": [item.support_word_sha256 for item in supports],
        "support_replay_count": replay_count,
        "index_sha256": _candidate_index_sha256(problem),
    }
    report_sha = stable_digest(payload)
    port_hist = (() if census.retained_core_count == 0 else tuple(
        (domain.port_cell, census.retained_core_count)
        for domain in problem.port_domains
    ))
    return RootRepeatedPortReport(
        root_ordinal, problem.problem_sha256, _catalog_sha256(root_ordinal),
        census.census_sha256, report_sha, True, census.total_core_count,
        census.processed_core_count, census.permanent_pruned_core_count,
        census.visited_leaf_count, census.retained_core_count, oriented,
        oriented, oriented, census.residual_weight_histogram,
        census.weight_nu_c_histogram, port_hist,
        tuple(radius[distance] for distance in PLAN13_DISTANCE_BANDS),
        sum(radius.values()), sum(radius.values()), distance_histogram,
        overlap_histogram, None if minimum_key is None else minimum_key[0],
        minimum_witness, pairs, compatible, low_band, reachable,
        len(supports), replay_count,
        None if not supports else supports[0].support_word_sha256,
        len(supports), outcomes["positive"], outcomes["negative"],
        outcomes["unknown"], outcomes["unknown"] == 0, True,
        census.transitions, queries, supports, payload["index_sha256"],
    )


def _diagnostic_report(
    root_ordinal: int,
    *,
    verify_routes: bool,
) -> RootRepeatedPortDiagnosticReport:
    problem = problem_from_root(anchored_roots()[root_ordinal])
    census = aggregate_six_port_cores(
        problem, residual_threshold=PLAN13_DIAGNOSTIC_THRESHOLD,
        accepted_weights=PLAN13_DIAGNOSTIC_WEIGHTS,
    )
    shell: Counter[tuple[int, int, str, int, str, int]] = Counter()
    teacher_by_class = {}
    oriented = 0
    queries = 0
    for core in iter_census_cores_lossless(problem, census):
        used = tuple(sorted(core.goals))
        for port_index, base in enumerate(core.choices):
            oriented += 1
            queries += 1
            index = root_port_incidence_index(root_ordinal, port_index)
            candidates = index.query_bitset(
                used, core.rho_mask, base.column, core.columns,
                radius=PLAN13_DIAGNOSTIC_RADIUS,
            )
            if verify_routes and oriented <= 24:
                _require(candidates == index.query_direct(
                    used, core.rho_mask, base.column, core.columns,
                    radius=PLAN13_DIAGNOSTIC_RADIUS,
                ) == index.query_subset(
                    used, core.rho_mask, base.column, core.columns,
                    radius=PLAN13_DIAGNOSTIC_RADIUS,
                ), "three diagnostic candidate routes disagree")
            for candidate in candidates:
                distance = (core.rho_mask ^ candidate.off_port_mask).bit_count()
                if distance != PLAN13_DIAGNOSTIC_RADIUS:
                    continue
                intersection = (core.rho_mask & candidate.off_port_mask).bit_count()
                teacher_class = (
                    base.port_cell, core.rho_mask.bit_count(), base.profile,
                    candidate.off_port_mask.bit_count(), candidate.profile,
                    intersection,
                )
                shell[teacher_class] += 1
                if teacher_class not in teacher_by_class:
                    witness = incidence_witness(
                        root_ordinal, core, port_index, candidate,
                    )
                    replay_incidence_witness(root_ordinal, witness)
                    teacher_by_class[teacher_class] = witness
    teachers = tuple(sorted(teacher_by_class.values(), key=lambda item: (
        item.core_ordinal, item.distinguished_port,
        item.candidate_goal, item.candidate_column,
    )))
    histogram = tuple(
        (*key, count, count) for key, count in sorted(shell.items())
    )
    payload = {
        "schema": "plan13_root_distance12_teacher_report_v1",
        "root_ordinal": root_ordinal,
        "problem_sha256": problem.problem_sha256,
        "catalog_sha256": _catalog_sha256(root_ordinal),
        "census_sha256": census.census_sha256,
        "retained_core_count": census.retained_core_count,
        "oriented_concrete_count": oriented,
        "radius12_shell_histogram": [list(row) for row in histogram],
        "teacher_class_witness_sha256": [
            item.witness_sha256 for item in teachers
        ],
    }
    report_sha = stable_digest(payload)
    return RootRepeatedPortDiagnosticReport(
        root_ordinal, problem.problem_sha256, _catalog_sha256(root_ordinal),
        report_sha, report_sha, True, census.total_core_count,
        census.processed_core_count, census.permanent_pruned_core_count,
        census.visited_leaf_count, census.retained_core_count, oriented,
        census.residual_weight_histogram, sum(shell.values()),
        sum(shell.values()), histogram,
        None if not teachers else min(teachers, key=lambda item: (
            item.core_ordinal, item.distinguished_port,
            item.candidate_goal, item.candidate_column,
        )), census.transitions,
        queries, True, teachers,
    )


def root_repeated_port_report(
    root_or_anchor: int | AnchoredRoot,
    *,
    diagnostic: bool = False,
    verify_routes: bool = False,
) -> RootRepeatedPortReport | RootRepeatedPortDiagnosticReport:
    """Run one complete literal root in support or diagnostic mode."""

    roots = anchored_roots()
    if type(root_or_anchor) is AnchoredRoot:
        _require(roots[root_or_anchor.ordinal] == root_or_anchor,
                 "repeated-port report rejected a forged root")
        ordinal = root_or_anchor.ordinal
    else:
        _require(type(root_or_anchor) is int
                 and 0 <= root_or_anchor < len(roots),
                 "repeated-port root is out of range")
        ordinal = root_or_anchor
    _require(type(diagnostic) is bool and type(verify_routes) is bool,
             "repeated-port mode flags are malformed")
    return (_diagnostic_report(ordinal, verify_routes=verify_routes)
            if diagnostic
            else _support_report(ordinal, verify_routes=verify_routes))


__all__ = [
    "PLAN13_DIAGNOSTIC_RADIUS", "PLAN13_DIAGNOSTIC_THRESHOLD",
    "PLAN13_DISTANCE_BANDS", "PLAN13_RADIUS", "PLAN13_SUPPORT_THRESHOLD",
    "Plan13RepeatedPortError", "Plan13SupportWord",
    "RootPortIncidenceIndex", "RootRepeatedPortDiagnosticReport",
    "RootRepeatedPortReport", "incidence_witness",
    "base_free_orientation_control",
    "iter_bucket_cores_lossless", "iter_census_cores_lossless",
    "pair_size_ceiling", "repeated_port_overlap_floor",
    "replay_incidence_witness", "root_port_incidence_index",
    "root_repeated_port_report", "threshold_is_complete",
    "verify_two_sided_equation",
]
