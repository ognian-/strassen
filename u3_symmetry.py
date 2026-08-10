#!/usr/bin/env python3
"""Verified permutation-monomial target action on the canonical U3 chart.

The implemented group is the explicit target-preserving action
``(S3^3) semidirect S3`` of order 1,296.  Nothing in this module claims that
this group is the full setwise stabilizer of the support-at-most-two chart.
"""

from __future__ import annotations

from collections import Counter, deque
from dataclasses import dataclass
from functools import lru_cache
from itertools import permutations, product
from types import MappingProxyType
from typing import Iterable, Mapping, Sequence

from u3_compiler import (
    PROFILE_ORDER,
    U3_CELL_COUNT,
    ColumnRecord,
    cell_index,
    compile_columns,
    entry_index,
    raw_dictionary,
    seed_pair_index,
    support_from_mask,
    support_mask,
)


PERMUTATIONS = tuple(permutations(range(3)))
IDENTITY_PERMUTATION = (0, 1, 2)
# Factor 0=A joins I--J, factor 1=B joins J--K, factor 2=C joins I--K.
FACTOR_ENDPOINTS = ((0, 1), (1, 2), (0, 2))
ENDPOINT_FACTOR = {frozenset(endpoints): factor
                   for factor, endpoints in enumerate(FACTOR_ENDPOINTS)}
EXPECTED_GROUP_ORDER = 1_296


class U3SymmetryError(ValueError):
    """Raised when a group element, action, or canonical object is malformed."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise U3SymmetryError(message)


def _is_permutation(value: object) -> bool:
    return (type(value) is tuple and len(value) == 3
            and tuple(sorted(value)) == IDENTITY_PERMUTATION)


def _inverse_permutation(value: tuple[int, int, int]) -> tuple[int, int, int]:
    output = [0, 0, 0]
    for source, target in enumerate(value):
        output[target] = source
    return tuple(output)  # type: ignore[return-value]


@dataclass(frozen=True, slots=True)
class U3Symmetry:
    """One permutation-monomial target symmetry.

    ``color_permutation`` maps source matrix directions I,J,K to target
    directions.  ``value_permutations[c]`` maps the three indices within
    source direction ``c``.  This source-indexed convention makes the
    semidirect composition explicit rather than silently treating the group as
    a direct product.
    """

    value_permutations: tuple[
        tuple[int, int, int], tuple[int, int, int], tuple[int, int, int]
    ]
    color_permutation: tuple[int, int, int]

    def __post_init__(self) -> None:
        _require(type(self.value_permutations) is tuple
                 and len(self.value_permutations) == 3
                 and all(_is_permutation(value)
                         for value in self.value_permutations),
                 "value permutations are malformed")
        _require(_is_permutation(self.color_permutation),
                 "color permutation is malformed")

    @classmethod
    def identity(cls) -> "U3Symmetry":
        return cls((IDENTITY_PERMUTATION,) * 3, IDENTITY_PERMUTATION)

    def then(self, other: "U3Symmetry") -> "U3Symmetry":
        """Return ``other(self(x))`` using the source-indexed convention."""

        _require(type(other) is U3Symmetry, "can only compose U3 symmetries")
        color = tuple(other.color_permutation[self.color_permutation[source]]
                      for source in range(3))
        values = tuple(
            tuple(other.value_permutations[self.color_permutation[source]][
                self.value_permutations[source][value]
            ] for value in range(3))
            for source in range(3)
        )
        return U3Symmetry(values, color)  # type: ignore[arg-type]

    def inverse(self) -> "U3Symmetry":
        inverse_color = _inverse_permutation(self.color_permutation)
        values: list[tuple[int, int, int] | None] = [None, None, None]
        for source in range(3):
            target = self.color_permutation[source]
            values[target] = _inverse_permutation(self.value_permutations[source])
        return U3Symmetry(tuple(values), inverse_color)  # type: ignore[arg-type]

    def map_vertex(self, color: int, value: int) -> tuple[int, int]:
        _require(type(color) is int and type(value) is int
                 and 0 <= color < 3 and 0 <= value < 3,
                 "vertex coordinate is outside I,J,K times {0,1,2}")
        return self.color_permutation[color], self.value_permutations[color][value]

    def map_factor_entry(
        self, factor: int, coordinate: tuple[int, int]
    ) -> tuple[int, tuple[int, int]]:
        _require(type(factor) is int and 0 <= factor < 3,
                 "factor must be A, B, or C")
        first_color, second_color = FACTOR_ENDPOINTS[factor]
        first_target, first_value = self.map_vertex(first_color, coordinate[0])
        second_target, second_value = self.map_vertex(second_color, coordinate[1])
        target_factor = ENDPOINT_FACTOR[frozenset((first_target, second_target))]
        target_endpoints = FACTOR_ENDPOINTS[target_factor]
        if (first_target, second_target) == target_endpoints:
            target_coordinate = (first_value, second_value)
        else:
            _require((second_target, first_target) == target_endpoints,
                     "factor endpoints did not map to a target edge")
            target_coordinate = (second_value, first_value)
        return target_factor, target_coordinate

    @property
    def factor_permutation(self) -> tuple[int, int, int]:
        return tuple(self.map_factor_entry(factor, (0, 0))[0]
                     for factor in range(3))

    def profile_image(self, profile: str) -> str:
        _require(profile in PROFILE_ORDER, "unknown support profile")
        output = [""] * 3
        for source, target in enumerate(self.factor_permutation):
            output[target] = profile[source]
        return "".join(output)

    @lru_cache(maxsize=None)
    def entry_permutation(self) -> tuple[int, ...]:
        """Return the explicit action on all 27 entry-sign coordinates."""

        output = [0] * 27
        for factor in range(3):
            for row, column in product(range(3), repeat=2):
                target_factor, target_entry = self.map_factor_entry(
                    factor, (row, column)
                )
                output[entry_index(factor, (row, column))] = entry_index(
                    target_factor, target_entry
                )
        _require(tuple(sorted(output)) == tuple(range(27)),
                 "entry-coordinate action is not bijective")
        return tuple(output)

    @lru_cache(maxsize=None)
    def cell_permutation(self) -> tuple[int, ...]:
        """Return the explicit action on all 729 tensor-entry coordinates."""

        output = [0] * U3_CELL_COUNT
        for source in range(U3_CELL_COUNT):
            ic = source % 9
            quotient = source // 9
            ib = quotient % 9
            ia = quotient // 9
            entries = ((ia // 3, ia % 3), (ib // 3, ib % 3),
                       (ic // 3, ic % 3))
            target_entries: list[tuple[int, int] | None] = [None, None, None]
            for factor, coordinate in enumerate(entries):
                target_factor, target_coordinate = self.map_factor_entry(
                    factor, coordinate
                )
                target_entries[target_factor] = target_coordinate
            output[source] = cell_index(*target_entries)  # type: ignore[arg-type]
        _require(tuple(sorted(output)) == tuple(range(U3_CELL_COUNT)),
                 "tensor-cell action is not bijective")
        return tuple(output)

    @lru_cache(maxsize=None)
    def goal_permutation(self) -> tuple[int, ...]:
        """Return the faithful action on target triples indexed by ``i,j,k``."""

        output = [0] * 27
        for i, j, k in product(range(3), repeat=3):
            target_values = [0, 0, 0]
            for source_color, value in enumerate((i, j, k)):
                target_color, target_value = self.map_vertex(source_color, value)
                target_values[target_color] = target_value
            source = (i * 3 + j) * 3 + k
            output[source] = (target_values[0] * 3 + target_values[1]) * 3 + target_values[2]
        _require(tuple(sorted(output)) == tuple(range(27)),
                 "target-triple action is not bijective")
        return tuple(output)

    def map_support_masks(
        self, supports: tuple[int, int, int]
    ) -> tuple[int, int, int]:
        _require(type(supports) is tuple and len(supports) == 3,
                 "factor-support key is malformed")
        output = [0, 0, 0]
        for source_factor, mask in enumerate(supports):
            target_factor: int | None = None
            target_support = []
            for coordinate in support_from_mask(mask):
                mapped_factor, mapped_coordinate = self.map_factor_entry(
                    source_factor, coordinate
                )
                if target_factor is None:
                    target_factor = mapped_factor
                _require(mapped_factor == target_factor,
                         "one factor support split across target factors")
                target_support.append(mapped_coordinate)
            _require(target_factor is not None, "empty factor support")
            output[target_factor] = support_mask(target_support)
        return tuple(output)  # type: ignore[return-value]

    def column_image(self, index: int) -> int:
        records = compile_columns()
        _require(type(index) is int and 0 <= index < len(records),
                 "column index is outside the U3 dictionary")
        return _column_key_to_index()[
            self.map_support_masks(records[index].factor_support_masks)
        ]


@lru_cache(maxsize=1)
def _column_key_to_index() -> Mapping[tuple[int, int, int], int]:
    output = {record.factor_support_masks: record.index for record in compile_columns()}
    _require(len(output) == 91_125, "canonical column support keys are not injective")
    return MappingProxyType(output)


@lru_cache(maxsize=1)
def symmetry_group() -> tuple[U3Symmetry, ...]:
    """Return all 1,296 distinct group elements in deterministic order."""

    group = tuple(
        U3Symmetry((p_i, p_j, p_k), color)
        for p_i, p_j, p_k, color in product(PERMUTATIONS, repeat=4)
    )
    _require(len(group) == len(set(group)) == EXPECTED_GROUP_ORDER,
             "permutation-monomial group does not have order 1,296")
    return group


def _adjacent_transposition(left: int, right: int) -> tuple[int, int, int]:
    output = list(range(3))
    output[left], output[right] = output[right], output[left]
    return tuple(output)  # type: ignore[return-value]


@lru_cache(maxsize=1)
def symmetry_generators() -> tuple[U3Symmetry, ...]:
    """Return six index and two required factor transposition generators."""

    generators: list[U3Symmetry] = []
    for color in range(3):
        for pair in ((0, 1), (1, 2)):
            values = [IDENTITY_PERMUTATION] * 3
            values[color] = _adjacent_transposition(*pair)
            generators.append(U3Symmetry(tuple(values), IDENTITY_PERMUTATION))  # type: ignore[arg-type]
    for pair in ((0, 1), (1, 2)):
        generators.append(U3Symmetry(
            (IDENTITY_PERMUTATION,) * 3,
            _adjacent_transposition(*pair),
        ))
    _require(len(generators) == len(set(generators)) == 8,
             "U3 generator family changed")
    return tuple(generators)


@lru_cache(maxsize=None)
def column_permutation(symmetry: U3Symmetry) -> tuple[int, ...]:
    """Materialize one exact dictionary action when repeated use warrants it."""

    _require(type(symmetry) is U3Symmetry, "column action requires a U3 symmetry")
    output = tuple(symmetry.column_image(index) for index in range(91_125))
    _require(len(set(output)) == len(output), "column action is not bijective")
    return output


def apply_word(symmetry: U3Symmetry, word: Iterable[int]) -> tuple[int, ...]:
    """Apply one symmetry to an unordered distinct column word."""

    supplied = tuple(word)
    _require(all(type(index) is int and 0 <= index < 91_125 for index in supplied),
             "word contains an invalid U3 column index")
    _require(len(set(supplied)) == len(supplied), "word contains a duplicate column")
    return tuple(sorted(symmetry.column_image(index) for index in supplied))


def canonical_word(
    word: Iterable[int], *, group: Sequence[U3Symmetry] | None = None
) -> tuple[int, ...]:
    """Return the lexicographically least image under the declared target group."""

    supplied = tuple(word)
    active_group = symmetry_group() if group is None else tuple(group)
    _require(active_group and all(type(element) is U3Symmetry for element in active_group),
             "canonicalization group is malformed")
    return min(apply_word(element, supplied) for element in active_group)


def word_stabilizer(word: Iterable[int]) -> tuple[U3Symmetry, ...]:
    """Return the setwise stabilizer used after committing a concrete word."""

    supplied = tuple(sorted(word))
    _require(len(set(supplied)) == len(supplied), "word contains duplicates")
    return tuple(element for element in symmetry_group()
                 if apply_word(element, supplied) == supplied)


@lru_cache(maxsize=1)
def goal_cells() -> tuple[int, ...]:
    return tuple(cell_index((i, j), (j, k), (i, k))
                 for i, j, k in product(range(3), repeat=3))


def _normalize_seed_matching(
    matching: Iterable[Iterable[int]],
) -> tuple[tuple[int, int], ...]:
    pairs = tuple(sorted(tuple(sorted(pair)) for pair in matching))
    _require(all(len(pair) == 2 and pair[0] != pair[1] for pair in pairs),
             "seed matching must contain two-element edges")
    endpoints = tuple(endpoint for pair in pairs for endpoint in pair)
    _require(len(set(endpoints)) == len(endpoints),
             "q_goal=0 seed pairs must be disjoint")
    valid_goals = set(goal_cells())
    _require(set(endpoints) <= valid_goals, "seed matching contains a non-goal cell")
    _require(all(pair in seed_pair_index() for pair in pairs),
             "seed matching contains a goal pair with no concrete seed column")
    return pairs


def apply_seed_matching(
    symmetry: U3Symmetry, matching: Iterable[Iterable[int]]
) -> tuple[tuple[int, int], ...]:
    """Apply the target action to a disjoint concrete goal-cell matching."""

    pairs = _normalize_seed_matching(matching)
    cell_action = symmetry.cell_permutation()
    return tuple(sorted(tuple(sorted((cell_action[left], cell_action[right])))
                        for left, right in pairs))


def seed_matching_orbit(
    matching: Iterable[Iterable[int]],
) -> tuple[tuple[tuple[int, int], ...], ...]:
    pairs = _normalize_seed_matching(matching)
    return tuple(sorted({apply_seed_matching(element, pairs)
                         for element in symmetry_group()}))


def canonical_seed_matching(
    matching: Iterable[Iterable[int]],
) -> tuple[tuple[int, int], ...]:
    """Canonicalize a q_goal=0 seed matching before concrete seed choice."""

    return seed_matching_orbit(matching)[0]


def seed_matching_stabilizer(
    matching: Iterable[Iterable[int]],
) -> tuple[U3Symmetry, ...]:
    pairs = _normalize_seed_matching(matching)
    return tuple(element for element in symmetry_group()
                 if apply_seed_matching(element, pairs) == pairs)


@lru_cache(maxsize=1)
def column_orbits() -> tuple[tuple[int, ...], ...]:
    """Partition all columns under the eight verified generators."""

    generator_actions = tuple(column_permutation(generator)
                              for generator in symmetry_generators())
    unseen = bytearray(b"\x01") * 91_125
    output: list[tuple[int, ...]] = []
    for representative in range(91_125):
        if not unseen[representative]:
            continue
        unseen[representative] = 0
        orbit = {representative}
        frontier = deque((representative,))
        while frontier:
            current = frontier.popleft()
            for action in generator_actions:
                image = action[current]
                if image not in orbit:
                    orbit.add(image)
                    unseen[image] = 0
                    frontier.append(image)
        output.append(tuple(sorted(orbit)))
    _require(sum(map(len, output)) == 91_125,
             "column orbits do not partition the dictionary")
    return tuple(output)


def _verify_generator(
    generator: U3Symmetry, records: Sequence[ColumnRecord], goal: int
) -> dict[str, object]:
    action = column_permutation(generator)
    cell_action = generator.cell_permutation()
    entry_action = generator.entry_permutation()
    target_image = 0
    for cell in range(U3_CELL_COUNT):
        if (goal >> cell) & 1:
            target_image |= 1 << cell_action[cell]
    _require(target_image == goal, "generator does not preserve Phi_3")
    factor_preserving = generator.factor_permutation == (0, 1, 2)
    for record, image_index in zip(records, action):
        image = records[image_index]
        mapped_cells = tuple(sorted(cell_action[cell] for cell in record.box_cells))
        _require(mapped_cells == image.box_cells,
                 "generator expansion action is not equivariant")
        _require(record.goal_bucket == image.goal_bucket,
                 "generator changes a goal-incidence bucket")
        expected_profile = generator.profile_image(record.profile)
        _require(image.profile == expected_profile,
                 "generator profile-coordinate action is not equivariant")
        if factor_preserving:
            _require(image.profile == record.profile,
                     "factor-preserving generator changes a profile")
        source_entries = {
            entry_index(factor, coordinate)
            for factor, mask in enumerate(record.factor_support_masks)
            for coordinate in support_from_mask(mask)
        }
        image_entries = {
            entry_index(factor, coordinate)
            for factor, mask in enumerate(image.factor_support_masks)
            for coordinate in support_from_mask(mask)
        }
        _require({entry_action[index] for index in source_entries} == image_entries,
                 "entry-coordinate action is not equivariant on a column support")

    # Entry Hamming weight is useful only when the same coordinate permutation
    # also transports the complete local occurrence/cost table.  Check every
    # state of one concrete representative of each profile, including factor-
    # permuting generators rather than inferring this from a profile label.
    for profile in PROFILE_ORDER:
        record = next(record for record in records if record.profile == profile)
        image = records[action[record.index]]
        image_positions = {cell: position
                           for position, cell in enumerate(image.box_cells)}
        image_states = {state.occurrence_mask: state for state in image.local_states}
        for state in record.local_states:
            mapped_state = 0
            for position, cell in enumerate(record.box_cells):
                if (state.occurrence_mask >> position) & 1:
                    mapped_state |= 1 << image_positions[cell_action[cell]]
            target_state = image_states[mapped_state]
            _require(target_state.cost_polynomial == state.cost_polynomial
                     and target_state.minimum_entry_weight
                     == state.minimum_entry_weight,
                     "local occurrence costs are not entry-metric equivariant")
    return {
        "factor_permutation": list(generator.factor_permutation),
        "factor_preserving": factor_preserving,
        "column_bijection": True,
        "target_preserved": True,
        "expansion_equivariant": True,
        "goal_bucket_preserved": True,
        "profile_equivariant": True,
        "entry_coordinate_bijection": len(set(entry_action)) == 27,
        "entry_support_equivariant": True,
        "local_cost_metric_equivariant": True,
    }


@lru_cache(maxsize=2)
def verify_symmetry(*, exhaustive_group_closure: bool = True) -> dict[str, object]:
    """Run full-dictionary generator checks and exact finite group controls."""

    group = symmetry_group()
    group_set = set(group)
    identity = U3Symmetry.identity()
    _require(identity in group_set, "group omits its identity")
    _require(all(element.then(identity) == identity.then(element) == element
                 for element in group), "group identity law failed")
    _require(all(element.inverse() in group_set
                 and element.then(element.inverse()) == identity
                 and element.inverse().then(element) == identity
                 for element in group), "group inverse law failed")
    if exhaustive_group_closure:
        _require(all(left.then(right) in group_set
                     for left in group for right in group),
                 "group is not closed under semidirect composition")

    # Verify that the declared semidirect product law composes each concrete
    # action in the documented order.  Generator pairs suffice because all
    # action maps are homomorphisms and the generators span the checked group.
    generators = symmetry_generators()
    for left, right in product(generators, repeat=2):
        composed = left.then(right)
        for action_name in ("goal_permutation", "entry_permutation", "cell_permutation"):
            left_action = getattr(left, action_name)()
            right_action = getattr(right, action_name)()
            composed_action = getattr(composed, action_name)()
            _require(composed_action == tuple(
                right_action[left_action[index]] for index in range(len(left_action))
            ), f"{action_name} does not respect semidirect composition")
    generators = symmetry_generators()
    _require(all(left.then(middle).then(right)
                 == left.then(middle.then(right))
                 for left in generators for middle in generators
                 for right in generators),
             "semidirect composition failed the generator associativity control")

    target_actions = {element.goal_permutation() for element in group}
    _require(len(target_actions) == EXPECTED_GROUP_ORDER,
             "target-triple action is not faithful")
    records = compile_columns()
    _, _, goal, _ = raw_dictionary()
    generator_checks = tuple(_verify_generator(generator, records, goal)
                             for generator in generators)

    orbits = column_orbits()
    orbit_sizes = Counter(map(len, orbits))
    for orbit in orbits:
        representative = orbit[0]
        images = {element.column_image(representative) for element in group}
        stabilizer_order = sum(element.column_image(representative) == representative
                               for element in group)
        _require(images == set(orbit),
                 "generator orbit differs from the full group orbit")
        _require(len(orbit) * stabilizer_order == EXPECTED_GROUP_ORDER,
                 "column orbit-stabilizer identity failed")

    return {
        "schema": "U3-PERMUTATION-MONOMIAL-SYMMETRY-V1",
        "group_order": len(group),
        "generator_count": len(symmetry_generators()),
        "target_action_order": len(target_actions),
        "target_action_faithful": True,
        "identity_verified": True,
        "inverses_verified": True,
        "associativity_verified_on_generators": True,
        "closure_verified": exhaustive_group_closure,
        "concrete_action_composition_verified": True,
        "generator_checks": list(generator_checks),
        "column_orbit_count": len(orbits),
        "column_orbit_size_histogram": {
            str(size): count for size, count in sorted(orbit_sizes.items())
        },
        "column_orbit_cardinality_sum": sum(map(len, orbits)),
        "orbit_stabilizer_verified": True,
        "scope": {
            "implemented_group": "(S3^3) semidirect S3 target action",
            "full_chart_stabilizer_claimed": False,
            "diagonal_sign_translations_included": False,
            "wider_GF2_support_actions_included": False,
        },
    }


__all__ = [
    "EXPECTED_GROUP_ORDER", "U3Symmetry", "U3SymmetryError", "apply_seed_matching",
    "apply_word", "canonical_seed_matching", "canonical_word", "column_orbits",
    "column_permutation", "goal_cells", "seed_matching_orbit",
    "seed_matching_stabilizer", "symmetry_generators", "symmetry_group",
    "verify_symmetry", "word_stabilizer",
]
