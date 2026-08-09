#!/usr/bin/env python3
"""Exact arbitrary-subset finite product-action tower census (plan-3, Step 14).

For k=1,2,3 this computes Burnside subset-orbit generating functions through
weight 14 for the product action of G wr S_k on X^k, for both authoritative
U2 domains X: all 1,000 gadget columns and the 448 goal-covering columns.

Cycle histograms are recovered from fixed points of powers of each wreath
element using only the 16-element base-group composition table.  No X^k point
set is materialized.  Small C2 actions are also checked by explicit brute
force.  These remain arbitrary-subset counts: the separate Plan-5 Phase-4
work in ``syndrome_census.py`` enforces the tensor target exactly for K1
weights W0--W4 and K2 weights W0--W3.  The finite results do not supply a
Meinardus/Hayman asymptotic.
"""

from __future__ import annotations

import itertools
from collections import Counter
from dataclasses import dataclass
from math import comb, factorial

from gadget_isotropy import get_u2_isotropy
from gadget_universe import pop


MAX_WEIGHT = 14

ORBIT_CENSUS_FULL_K1 = (
    1,
    82,
    31902,
    10399166,
    2588858618,
    515647830094,
    85510905223806,
    12142539034503746,
    1507192546202692669,
    166126110441059894392,
    16463097530730531244824,
    1481678777618457760713288,
    122115025920623585166927832,
    9280741969953677238565983784,
    654292308881610868741229933912,
)
ORBIT_CENSUS_GOAL_K1 = (
    1,
    36,
    6475,
    932511,
    103534819,
    9191272423,
    678604379983,
    42848843541154,
    2362041356407198,
    115477568009616650,
    5069465177941700637,
    201856885761352164477,
    7350954920749127845601,
    246539718865060243911173,
    7660341264651680000062529,
)


class TowerVerificationError(RuntimeError):
    pass


def require(condition: bool, message: str) -> None:
    if not condition:
        raise TowerVerificationError(message)


def compose_permutations(left: tuple[int, ...],
                         right: tuple[int, ...]) -> tuple[int, ...]:
    """left after right, for source->destination permutation tuples."""
    return tuple(left[right[i]] for i in range(len(right)))


@dataclass(frozen=True)
class BaseGroup:
    permutations: tuple[tuple[int, ...], ...]
    composition: tuple[tuple[int, ...], ...]
    identity: int

    @property
    def order(self) -> int:
        return len(self.permutations)


def build_base_group(permutations: tuple[tuple[int, ...], ...]) -> BaseGroup:
    require(permutations and len(set(permutations)) == len(permutations),
            "base group permutations must be nonempty and distinct")
    degree = len(permutations[0])
    require(all(len(permutation) == degree and len(set(permutation)) == degree
                for permutation in permutations),
            "base action contains a non-bijection or inconsistent degree")
    index = {permutation: i for i, permutation in enumerate(permutations)}
    identity_permutation = tuple(range(degree))
    require(identity_permutation in index, "base group identity is missing")
    table = []
    for left in permutations:
        row = []
        for right in permutations:
            composite = compose_permutations(left, right)
            require(composite in index, "base permutations are not closed")
            row.append(index[composite])
        table.append(tuple(row))
    return BaseGroup(permutations, tuple(table), index[identity_permutation])


@dataclass(frozen=True)
class ProductState:
    coordinate_permutation: tuple[int, ...]  # source slot -> destination slot
    edge_labels: tuple[int, ...]             # base map along that source edge


def identity_state(k: int, identity: int) -> ProductState:
    return ProductState(tuple(range(k)), (identity,) * k)


def initial_state(base_labels: tuple[int, ...],
                  sigma: tuple[int, ...]) -> ProductState:
    """State for y_i=g_i(x_{sigma^-1(i)})."""
    k = len(base_labels)
    require(len(sigma) == k and set(sigma) == set(range(k)),
            "slot permutation is invalid")
    # A value in source slot j moves to sigma(j), then g_{sigma(j)} acts.
    return ProductState(sigma, tuple(base_labels[sigma[j]] for j in range(k)))


def compose_states(left: ProductState, right: ProductState,
                   composition: tuple[tuple[int, ...], ...]) -> ProductState:
    """left after right."""
    k = len(left.coordinate_permutation)
    coordinate = tuple(
        left.coordinate_permutation[right.coordinate_permutation[source]]
        for source in range(k)
    )
    edges = tuple(
        composition[left.edge_labels[right.coordinate_permutation[source]]]
                   [right.edge_labels[source]]
        for source in range(k)
    )
    return ProductState(coordinate, edges)


def fixed_points_of_state(state: ProductState,
                          composition: tuple[tuple[int, ...], ...],
                          identity: int,
                          base_fixed_points: tuple[int, ...]) -> int:
    """Solve slot-cycle equations; multiply fixed counts of edge composites."""
    k = len(state.coordinate_permutation)
    seen = set()
    total = 1
    for start in range(k):
        if start in seen:
            continue
        current = start
        composite = identity
        while current not in seen:
            seen.add(current)
            composite = composition[state.edge_labels[current]][composite]
            current = state.coordinate_permutation[current]
        require(current == start, "coordinate state is not a permutation cycle")
        total *= base_fixed_points[composite]
    return total


def product_action_cycle_histogram(base_labels: tuple[int, ...],
                                   sigma: tuple[int, ...],
                                   group: BaseGroup,
                                   base_fixed_points: tuple[int, ...],
                                   domain_size: int) -> Counter:
    """Cycle counts of one wreath element on X^k, without constructing X^k."""
    k = len(base_labels)
    generator = initial_state(base_labels, sigma)
    identity = identity_state(k, group.identity)
    power = identity
    fixed_by_power: dict[int, int] = {}
    order = None
    for exponent in range(1, 97):
        power = compose_states(generator, power, group.composition)
        fixed_by_power[exponent] = fixed_points_of_state(
            power, group.composition, group.identity, base_fixed_points)
        if power == identity:
            order = exponent
            break
    require(order is not None, "wreath element order exceeded the checked bound")
    require(fixed_by_power[order] == domain_size ** k,
            "identity power does not fix the whole product domain")

    cycle_counts = Counter()
    for length in (value for value in range(1, order + 1) if order % value == 0):
        accounted = sum(divisor * cycle_counts[divisor]
                        for divisor in cycle_counts if length % divisor == 0)
        remaining = fixed_by_power[length] - accounted
        require(remaining >= 0 and remaining % length == 0,
                "fixed-power data do not recover integral cycle counts")
        count = remaining // length
        if count:
            cycle_counts[length] = count
    require(sum(length * count for length, count in cycle_counts.items()) ==
            domain_size ** k,
            "cycle histogram has the wrong product-action degree")
    return cycle_counts


def fixed_subset_polynomial(cycle_counts: Counter,
                            max_weight: int) -> tuple[int, ...]:
    """Truncate product_L (1+z^L)^c_L exactly through max_weight."""
    polynomial = [0] * (max_weight + 1)
    polynomial[0] = 1
    for length, count in sorted(cycle_counts.items()):
        factor = [(j * length, comb(count, j))
                  for j in range(max_weight // length + 1)]
        updated = [0] * (max_weight + 1)
        for old_degree, old_coefficient in enumerate(polynomial):
            if not old_coefficient:
                continue
            for added_degree, factor_coefficient in factor:
                degree = old_degree + added_degree
                if degree > max_weight:
                    break
                updated[degree] += old_coefficient * factor_coefficient
        polynomial = updated
    return tuple(polynomial)


@dataclass(frozen=True)
class CensusResult:
    base_domain_size: int
    level: int
    group_order: int
    orbit_counts: tuple[int, ...]
    cycle_index_terms: tuple[tuple[tuple[tuple[int, int], ...], int], ...]

    @property
    def cycle_type_count(self) -> int:
        return len(self.cycle_index_terms)


def wreath_elements(base_order: int, k: int):
    for sigma in itertools.permutations(range(k)):
        for labels in itertools.product(range(base_order), repeat=k):
            yield labels, sigma


def burnside_subset_census(group: BaseGroup, base_fixed_points: tuple[int, ...],
                           domain_size: int, k: int,
                           max_weight: int = MAX_WEIGHT) -> CensusResult:
    require(len(base_fixed_points) == group.order,
            "fixed-point table does not match the base group")
    totals = [0] * (max_weight + 1)
    cycle_types = Counter()
    elements = 0
    for labels, sigma in wreath_elements(group.order, k):
        cycle_counts = product_action_cycle_histogram(
            labels, sigma, group, base_fixed_points, domain_size)
        cycle_types[tuple(sorted(cycle_counts.items()))] += 1
        polynomial = fixed_subset_polynomial(cycle_counts, max_weight)
        for weight, coefficient in enumerate(polynomial):
            totals[weight] += coefficient
        elements += 1
    expected_order = group.order ** k * factorial(k)
    require(elements == expected_order, "wreath-element enumeration is incomplete")
    require(all(total % expected_order == 0 for total in totals),
            "Burnside average is not integral")
    orbit_counts = tuple(total // expected_order for total in totals)
    require(orbit_counts[0] == 1, "empty subset must form one orbit")
    require(sum(cycle_types.values()) == expected_order,
            "cycle-index multiplicities do not sum to the wreath-group order")
    return CensusResult(domain_size, k, expected_order, orbit_counts,
                        tuple(sorted(cycle_types.items())))


def fixed_points_on_domain(permutations: tuple[tuple[int, ...], ...],
                           domain: tuple[int, ...]) -> tuple[int, ...]:
    domain_set = set(domain)
    require(all({permutation[i] for i in domain_set} == domain_set
                for permutation in permutations),
            "base domain is not invariant")
    return tuple(sum(1 for i in domain if permutation[i] == i)
                 for permutation in permutations)


# ------------------------------------------------------------- brute fixtures

def explicit_point_permutation(base_permutations: tuple[tuple[int, ...], ...],
                               labels: tuple[int, ...],
                               sigma: tuple[int, ...]) -> tuple[int, ...]:
    base_degree = len(base_permutations[0])
    k = len(labels)
    points = list(itertools.product(range(base_degree), repeat=k))
    point_to_index = {point: i for i, point in enumerate(points)}
    inverse = [0] * k
    for source, destination in enumerate(sigma):
        inverse[destination] = source
    image = []
    for point in points:
        destination = tuple(
            base_permutations[labels[i]][point[inverse[i]]]
            for i in range(k)
        )
        image.append(point_to_index[destination])
    return tuple(image)


def explicit_cycle_histogram(permutation: tuple[int, ...]) -> Counter:
    seen = set()
    histogram = Counter()
    for start in range(len(permutation)):
        if start in seen:
            continue
        current = start
        length = 0
        while current not in seen:
            seen.add(current)
            current = permutation[current]
            length += 1
        histogram[length] += 1
    return histogram


def apply_point_permutation_to_subset(subset: int,
                                      permutation: tuple[int, ...]) -> int:
    image = 0
    value = subset
    while value:
        bit = value & -value
        image |= 1 << permutation[bit.bit_length() - 1]
        value ^= bit
    return image


def brute_subset_orbits(point_permutations: tuple[tuple[int, ...], ...]) -> tuple[int, ...]:
    degree = len(point_permutations[0])
    seen = set()
    counts = [0] * (degree + 1)
    for subset in range(1 << degree):
        if subset in seen:
            continue
        orbit = {apply_point_permutation_to_subset(subset, permutation)
                 for permutation in point_permutations}
        seen.update(orbit)
        counts[pop(subset)] += 1
    require(len(seen) == 1 << degree, "explicit subset orbits are incomplete")
    return tuple(counts)


def verify_small_product_actions() -> None:
    fixtures = (
        ("C2", ((0, 1), (1, 0)), 3),
        # S3 is nonabelian, so it catches reversed edge-composition order.
        ("S3", tuple(itertools.permutations(range(3))), 2),
    )
    for name, permutations, max_subset_level in fixtures:
        group = build_base_group(permutations)
        degree = len(permutations[0])
        fixed = fixed_points_on_domain(permutations, tuple(range(degree)))
        for k in (1, 2, 3):
            explicit_permutations = []
            for labels, sigma in wreath_elements(group.order, k):
                explicit = explicit_point_permutation(permutations, labels, sigma)
                symbolic = product_action_cycle_histogram(
                    labels, sigma, group, fixed, degree)
                require(symbolic == explicit_cycle_histogram(explicit),
                        f"symbolic/explicit cycle mismatch for {name} k={k}")
                explicit_permutations.append(explicit)
            if k <= max_subset_level:
                brute = brute_subset_orbits(tuple(explicit_permutations))
                symbolic_census = burnside_subset_census(
                    group, fixed, degree, k, max_weight=degree ** k)
                require(symbolic_census.orbit_counts == brute,
                        f"symbolic/explicit subset census mismatch for {name} k={k}")


def u2_censuses() -> tuple[tuple[str, CensusResult], ...]:
    action = get_u2_isotropy()
    group = build_base_group(action.gadget_permutations)
    full_domain = tuple(range(1000))
    goal_domain = action.goal_covering_indices
    domains = (
        ("all-1000", full_domain, ORBIT_CENSUS_FULL_K1),
        ("goal-covering-448", goal_domain, ORBIT_CENSUS_GOAL_K1),
    )
    results = []
    for label, domain, k1_fixture in domains:
        fixed = fixed_points_on_domain(action.gadget_permutations, domain)
        for k in (1, 2, 3):
            result = burnside_subset_census(group, fixed, len(domain), k)
            if k == 1:
                require(result.orbit_counts == k1_fixture,
                        f"{label}: k=1 does not match orbit_census.py")
            results.append((label, result))
    return tuple(results)


def print_census(label: str, result: CensusResult) -> None:
    print(f"\n{label}: k={result.level}, |X^k|={result.base_domain_size ** result.level}, "
          f"|G wr S_k|={result.group_order}, cycle types={result.cycle_type_count}")
    print(f"{'w':>3} {'arbitrary-subset orbits':>42}")
    for weight, count in enumerate(result.orbit_counts):
        print(f"{weight:3d} {count:42d}")


def main() -> None:
    print("arbitrary-subset")
    print("--- Step 14: exact finite product-action census ---")
    verify_small_product_actions()
    print("small C2/S3 product actions, cycle histograms, and subset orbits: PASS")
    results = u2_censuses()
    for label, result in results:
        print_census(label, result)
    print("\nlevel-1 full/goal tables match orbit_census.py through w=14: PASS")
    print("All counts here are arbitrary-subset orbits; no syndrome-validity claim is made.")
    print("Separate Phase-4 syndrome-valid coset slices: exact K1 W0-W4 and K2 W0-W3.")
    print("Meinardus/Hayman: NOT APPLIED — no proved infinite-level generating series.")


if __name__ == "__main__":
    main()
