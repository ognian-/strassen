#!/usr/bin/env python3
"""Exact equivariant K3,3 reconstruction on the complete GF(2) rank-7 locus."""

from __future__ import annotations

from collections import deque
from itertools import permutations
import json
from typing import Sequence

from brent import strassen_decomposition
from exact_linalg import BaseRing
from finite_normal_form import FORMAT_222, declared_orbit_rows
from intrinsic import (
    ColoredMatroidTriple, factor_matroid_triple, generalized_theta_matroid,
    legal_factor_orders, small_ground_automorphisms,
)
from tensor_scheme import Decomposition, RankOneTerm


GF2 = BaseRing.prime_field(2)


class K33Error(ValueError):
    """The proposed rank-oracle reconstruction is not exact or equivariant."""


def require(condition: bool, message: str) -> None:
    if not condition:
        raise K33Error(message)


def _vector(mask: int) -> tuple[int, int, int, int]:
    return tuple((mask >> index) & 1 for index in range(4))  # type: ignore[return-value]


def _decomposition(rows: Sequence[Sequence[int]]) -> Decomposition:
    space = FORMAT_222.tensor_space(GF2)
    return Decomposition(space, tuple(
        RankOneTerm(space, tuple(_vector(mask) for mask in row)) for row in rows
    ))


def _mapped_edge(edge: tuple[int, int], image: Sequence[int]) -> tuple[int, int]:
    return tuple(sorted((image[edge[0]], image[edge[1]])))  # type: ignore[return-value]


def _remapped_ranks(ranks: Sequence[int], new_to_old: Sequence[int]) -> tuple[int, ...]:
    output = []
    for new_mask in range(128):
        old_mask = 0
        for new, old in enumerate(new_to_old):
            if (new_mask >> new) & 1:
                old_mask |= 1 << old
        output.append(ranks[old_mask])
    return tuple(output)


def _all_isomorphisms(
    source: ColoredMatroidTriple,
    target: ColoredMatroidTriple,
    transformed_source: tuple[tuple[tuple[int, ...], tuple[tuple[int, ...], ...]], ...] | None = None,
) -> tuple[tuple[tuple[int, int, int], tuple[int, ...]], ...]:
    transformed = transformed_source or tuple(
        (order, tuple(_remapped_ranks(factor.rank_function, order)
                      for factor in source.factors))
        for order in permutations(range(7))
    )
    output = []
    for factor_order in legal_factor_orders(FORMAT_222):
        target_ranks = tuple(target.factors[index].rank_function for index in range(3))
        for order, source_ranks in transformed:
            if all(source_ranks[source_factor] == target_ranks[target_factor]
                   for target_factor, source_factor in enumerate(factor_order)):
                output.append((factor_order, order))
    return tuple(output)


def _verify_reconstruction_transport(
    source: dict[str, object],
    target: dict[str, object],
    factor_order: Sequence[int],
    new_to_old: Sequence[int],
) -> None:
    old_to_new = [0] * 7
    for new, old in enumerate(new_to_old):
        old_to_new[old] = new
    require(old_to_new[source["distinguished_element"]] == target["distinguished_element"],  # type: ignore[index]
            "cross-case isomorphism does not transport the distinguished element")
    source_matchings = source["colored_matchings"]
    target_matchings = target["colored_matchings"]
    for target_factor, source_factor in enumerate(factor_order):
        mapped = {
            _mapped_edge(tuple(edge), old_to_new)
            for edge in source_matchings[source_factor]  # type: ignore[index]
        }
        require(mapped == {tuple(edge) for edge in target_matchings[target_factor]},  # type: ignore[index]
                "cross-case isomorphism does not transport a colored matching")
    mapped_parts = {
        frozenset(old_to_new[value] for value in part)
        for part in source["bipartition_unordered"]  # type: ignore[union-attr]
    }
    require(mapped_parts == {frozenset(part) for part in target["bipartition_unordered"]},  # type: ignore[union-attr]
            "cross-case isomorphism does not transport the unordered bipartition")


def _reconstruct(triple: ColoredMatroidTriple) -> dict[str, object]:
    automorphisms = small_ground_automorphisms(triple)
    fixed = [element for element in range(7)
             if all(image[element] == element for image in automorphisms)]
    require(len(automorphisms) == 6 and len(fixed) == 1,
            "simultaneous rank-function automorphisms do not select one element")
    distinguished = fixed[0]
    others = tuple(element for element in range(7) if element != distinguished)
    new_to_old = (distinguished,) + others
    colored_matchings: list[tuple[tuple[int, int], ...]] = []
    for factor in triple.factors:
        relabeled = factor.reordered(new_to_old)
        circuits = tuple(mask for mask in relabeled.circuits
                         if mask.bit_count() == 3 and mask & 1)
        require(len(circuits) == 3, "a factor lacks three theta circuits through e")
        pairs_new = tuple(sorted(tuple(index for index in range(1, 7)
                                       if mask & (1 << index))
                                 for mask in circuits))
        require(sorted(value for pair in pairs_new for value in pair) == list(range(1, 7)),
                "theta circuits do not partition the other six elements")
        expected = generalized_theta_matroid(
            pairs_new, color=factor.color, ground_labels=relabeled.ground_labels
        )
        require(relabeled.rank_function == expected.rank_function,
                "full 128-entry factor rank oracle is not generalized theta")
        colored_matchings.append(tuple(sorted(
            tuple(sorted((new_to_old[left], new_to_old[right])))
            for left, right in pairs_new
        )))

    edges = set(edge for matching in colored_matchings for edge in matching)
    require(len(edges) == 9, "colored theta matchings do not have nine simple edges")
    adjacency = {vertex: set() for vertex in others}
    for left, right in edges:
        require(left != right and left in adjacency and right in adjacency,
                "reconstructed graph has a loop or uses the distinguished element")
        adjacency[left].add(right)
        adjacency[right].add(left)
    require(all(len(neighbors) == 3 for neighbors in adjacency.values()),
            "reconstructed graph is not cubic")
    side = {others[0]: 0}
    queue = deque((others[0],))
    while queue:
        vertex = queue.popleft()
        for neighbor in adjacency[vertex]:
            if neighbor not in side:
                side[neighbor] = 1 - side[vertex]
                queue.append(neighbor)
            else:
                require(side[neighbor] != side[vertex], "reconstructed graph is not bipartite")
    require(len(side) == 6, "reconstructed graph is disconnected")
    parts = tuple(sorted(tuple(sorted(vertex for vertex in others if side[vertex] == color))
                         for color in (0, 1)))
    require(tuple(map(len, parts)) == (3, 3), "reconstructed bipartition is not 3+3")
    require(edges == {tuple(sorted((left, right))) for left in parts[0] for right in parts[1]},
            "reconstructed graph is not the complete bipartite K3,3")

    for image in automorphisms:
        require(image[distinguished] == distinguished,
                "an exact rank automorphism moves the distinguished element")
        for matching in colored_matchings:
            require({ _mapped_edge(edge, image) for edge in matching } == set(matching),
                    "colored K3,3 reconstruction is not automorphism-equivariant")
        mapped_parts = {frozenset(image[value] for value in part) for part in parts}
        require(mapped_parts == {frozenset(part) for part in parts},
                "unordered bipartition is not automorphism-equivariant")
    return {
        "distinguished_element": distinguished,
        "automorphism_count": len(automorphisms),
        "colored_matchings": [[list(edge) for edge in matching]
                              for matching in colored_matchings],
        "bipartition_unordered": [list(part) for part in parts],
        "rank_entries_checked": 3 * 128,
    }


def _optional_rim_noninvariance(reconstruction: dict[str, object], triple: ColoredMatroidTriple) -> dict[str, int]:
    parts = reconstruction["bipartition_unordered"]
    left, right = tuple(parts[0]), tuple(parts[1])  # type: ignore[index]
    rim = (left[0], right[0], left[1], right[1], left[2], right[2])
    rim_edges = {tuple(sorted((rim[index], rim[(index + 1) % 6]))) for index in range(6)}
    automorphisms = small_ground_automorphisms(triple)
    preserved = sum({_mapped_edge(edge, image) for edge in rim_edges} == rim_edges
                    for image in automorphisms)
    require(preserved < len(automorphisms),
            "chosen Hamiltonian rim unexpectedly became canonical")
    return {"preserved_by": preserved, "moved_by": len(automorphisms) - preserved}


def build_report() -> dict[str, object]:
    orbit = declared_orbit_rows(strassen_decomposition(GF2), FORMAT_222)
    require(len(orbit) == 36, "complete GF(2) classification orbit is not 36 cases")
    legal_orders = legal_factor_orders(FORMAT_222)
    require(set(legal_orders) == set(permutations(range(3))) and len(legal_orders) == 6,
            "square-format legal factor orders are not all six permutations")
    reconstructions = []
    triples = []
    transport_checks = 0
    representative_triple = None
    for case_index, rows in enumerate(orbit):
        triple = factor_matroid_triple(_decomposition(rows))
        triples.append(triple)
        reconstruction = _reconstruct(triple)
        automorphisms = small_ground_automorphisms(triple)
        if representative_triple is None:
            representative_triple = triple
        for factor_order in legal_orders:
            permuted_factors = tuple(triple.factors[index] for index in factor_order)
            require(set(permuted_factors) == set(triple.factors),
                    "legal factor permutation changes the factor-rank constraints")
            expected_matchings = tuple(
                tuple(tuple(edge) for edge in reconstruction["colored_matchings"][index])
                for index in factor_order
            )  # type: ignore[index]
            for image in automorphisms:
                for matching in expected_matchings:
                    require({_mapped_edge(edge, image) for edge in matching} == set(matching),
                            "factor/ground transport changes a derived colored matching")
                transport_checks += 1
        reconstructions.append({"case": case_index, **reconstruction})
    representative = triples[0]
    representative_reconstruction = reconstructions[0]
    representative_automorphisms = small_ground_automorphisms(representative)
    transformed_representative = tuple(
        (order, tuple(_remapped_ranks(factor.rank_function, order)
                      for factor in representative.factors))
        for order in permutations(range(7))
    )
    cross_case_witnesses = []
    for case_index, (triple, reconstruction) in enumerate(zip(triples, reconstructions)):
        isomorphisms = _all_isomorphisms(
            representative, triple, transformed_representative
        )
        per_factor_order = {factor_order: [] for factor_order in legal_orders}
        for factor_order, order in isomorphisms:
            per_factor_order[factor_order].append(order)
            _verify_reconstruction_transport(
                representative_reconstruction, reconstruction, factor_order, order
            )
        require(len(isomorphisms) == 36
                and all(len(orders) == 6 for orders in per_factor_order.values()),
                "cross-case complete isomorphism universe is not six per legal factor order")
        for factor_order, orders in per_factor_order.items():
            base = min(orders)
            generated = {
                tuple(automorphism[old] for old in base)
                for automorphism in representative_automorphisms
            }
            require(generated == set(orders),
                    "cross-case isomorphisms are not one witness times all six source automorphisms")
        chosen_factor_order, chosen_order = min(isomorphisms)
        cross_case_witnesses.append({
            "case": case_index,
            "factor_order": list(chosen_factor_order),
            "target_new_to_source_old": list(chosen_order),
            "all_isomorphism_count": len(isomorphisms),
            "isomorphisms_per_legal_factor_order": 6,
        })
    histogram = {}
    for reconstruction in reconstructions:
        key = json.dumps({
            "automorphisms": reconstruction["automorphism_count"],
            "fixed": 1,
            "theta_factors": 3,
            "edges": 9,
            "part_sizes": [3, 3],
        }, sort_keys=True)
        histogram[key] = histogram.get(key, 0) + 1
    require(list(histogram.values()) == [36] and transport_checks == 36 * 6 * 6,
            "complete K3,3 case/transport coverage changed")
    rim = _optional_rim_noninvariance(reconstructions[0], representative_triple)  # type: ignore[arg-type]
    return {
        "schema": "P5-GF2-K33-RECONSTRUCTION-V1",
        "classification_cases": len(orbit),
        "legal_factor_permutations": len(legal_orders),
        "simultaneous_automorphisms_per_case": 6,
        "transport_checks": transport_checks,
        "case_histogram": histogram,
        "representative": reconstructions[0],
        "representative_to_case_witnesses": cross_case_witnesses,
        "cross_case_isomorphism_exhaustion": (
            "all 7! simultaneous ground orders times all six legal factor orders "
            "were checked against all 128 ranks in each factor"
        ),
        "selection_rule": (
            "unique common fixed element of the simultaneous complete-rank-function "
            "automorphism group; three theta circuits through it in each factor; "
            "union of the three derived colored matchings"
        ),
        "bipartition_is_unordered": True,
        "hamiltonian_rim_claimed": False,
        "optional_representative_rim_noninvariance": rim,
    }


if __name__ == "__main__":
    print(json.dumps(build_report(), sort_keys=True, indent=2))
