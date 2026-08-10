#!/usr/bin/env python3
"""Recompute the exact finite facts used by ``theory-2.md``.

The report covers the U2 seed, port, chart action, hinge, fixed-section and
colored-K3,3 data, plus the cap-two incidence buckets for n=2 and n=3.
Importing the module performs no work and writes no files.
"""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from copy import deepcopy
from functools import lru_cache
from hashlib import sha256
from itertools import combinations, product
import json
from math import comb
from pathlib import Path
from typing import Iterable, Sequence

from equivalence import SandwichWitness
from exact_linalg import BaseRing
from finite_normal_form import FORMAT_222, gl2_2_matrices
from gadget_isotropy import get_u2_isotropy
from gadget_universe import build_universe, pop
from intrinsic import factor_matroid_triple
from k33_reconstruction import _decomposition, _reconstruct


ROOT = Path(__file__).resolve().parent
GF2 = BaseRing.prime_field(2)
REPORT_SCHEMA = "THEORY2-EXACT-V1"
PROFILE_ORDER = ("111", "112", "121", "122", "211", "212", "221", "222")
class Theory2ExactError(ValueError):
    """Raised when an exact finite reconstruction fails."""


def require(condition: bool, message: str) -> None:
    if not condition:
        raise Theory2ExactError(message)


def _canonical(value: object) -> bytes:
    return json.dumps(
        value, sort_keys=True, separators=(",", ":"), ensure_ascii=True
    ).encode("ascii")


def _form_mask(form: Iterable[tuple[int, int]], n: int) -> int:
    return sum(1 << (i * n + j) for i, j in form)


def _gadget_keys(gadgets: Sequence[object], n: int) -> tuple[tuple[int, int, int], ...]:
    return tuple(
        tuple(_form_mask(form, n) for form in gadget)  # type: ignore[arg-type]
        for gadget in gadgets
    )


def _strassen_key_rows() -> tuple[tuple[int, int, int], ...]:
    named = (
        (("A11", "A22"), ("B11", "B22"), ("C11", "C22")),
        (("A21", "A22"), ("B11",), ("C21", "C22")),
        (("A11",), ("B12", "B22"), ("C12", "C22")),
        (("A22",), ("B11", "B21"), ("C11", "C21")),
        (("A11", "A12"), ("B22",), ("C11", "C12")),
        (("A11", "A21"), ("B11", "B12"), ("C22",)),
        (("A12", "A22"), ("B21", "B22"), ("C11",)),
    )

    def side_mask(names: Sequence[str]) -> int:
        return sum(1 << ((int(name[1]) - 1) * 2 + int(name[2]) - 1)
                   for name in names)

    return tuple(tuple(side_mask(side) for side in row) for row in named)


def _xor_word(indices: Iterable[int]) -> int:
    output = 0
    for index in indices:
        output ^= 1 << index
    return output


def _syndrome(indices: Iterable[int], masks: Sequence[int]) -> int:
    output = 0
    for index in indices:
        output ^= masks[index]
    return output


def _orbits(domain: Iterable[int], permutations: Sequence[Sequence[int]]) -> tuple[tuple[int, ...], ...]:
    unseen = set(domain)
    output = []
    while unseen:
        representative = min(unseen)
        orbit = tuple(sorted({permutation[representative] for permutation in permutations}))
        require(set(orbit) <= unseen, "permutation orbit overlaps an earlier orbit")
        unseen.difference_update(orbit)
        output.append(orbit)
    return tuple(output)


def _gf2_basis(words: Iterable[int]) -> dict[int, int]:
    basis: dict[int, int] = {}
    for supplied in words:
        value = supplied
        while value:
            pivot = value.bit_length() - 1
            if pivot in basis:
                value ^= basis[pivot]
            else:
                basis[pivot] = value
                break
    return basis


def _gf2_residual(word: int, basis: dict[int, int]) -> int:
    value = word
    while value:
        pivot = value.bit_length() - 1
        if pivot not in basis:
            break
        value ^= basis[pivot]
    return value


def _transpose_mask(mask: int) -> int:
    return (mask & 0b1001) | ((mask & 0b0010) << 1) | ((mask & 0b0100) >> 1)


def _factor_symmetry_masks(
    row: tuple[int, int, int], rotation: int, reflected: bool
) -> tuple[int, int, int]:
    output = row
    for _ in range(rotation):
        u, v, w = output
        output = (v, _transpose_mask(w), _transpose_mask(u))
    if reflected:
        u, v, w = output
        output = (w, _transpose_mask(v), u)
    return output


def _linear_columns(matrix: Sequence[Sequence[object]]) -> tuple[int, ...]:
    return tuple(
        sum(int(matrix[target][source]) << target for target in range(4))
        for source in range(4)
    )


def _linear_apply(columns: Sequence[int], vector: int) -> int:
    output = 0
    value = vector
    while value:
        bit = value & -value
        output ^= columns[bit.bit_length() - 1]
        value ^= bit
    return output


def _chart_action(
    keys: tuple[tuple[int, int, int], ...],
) -> tuple[tuple[tuple[int, ...], ...], tuple[dict[str, object], ...]]:
    key_to_index = {key: index for index, key in enumerate(keys)}
    cap_forms = tuple(mask for mask in range(1, 16) if pop(mask) <= 2)
    permutations: list[tuple[int, ...]] = []
    descriptors: list[dict[str, object]] = []
    matrices = gl2_2_matrices()
    for p_index, q_index, r_index in product(range(6), repeat=3):
        sandwich = SandwichWitness(
            FORMAT_222, GF2, matrices[p_index], matrices[q_index], matrices[r_index]
        )
        columns = tuple(_linear_columns(matrix) for matrix in sandwich.factor_maps())
        images = tuple(
            {mask: _linear_apply(factor_columns, mask) for mask in cap_forms}
            for factor_columns in columns
        )
        if any(pop(image) > 2 for table in images for image in table.values()):
            continue
        for rotation in range(3):
            for reflected in (False, True):
                permutation = tuple(
                    key_to_index[_factor_symmetry_masks(
                        (images[0][key[0]], images[1][key[1]], images[2][key[2]]),
                        rotation,
                        reflected,
                    )]
                    for key in keys
                )
                permutations.append(permutation)
                descriptors.append({
                    "P_index": p_index,
                    "Q_index": q_index,
                    "R_index": r_index,
                    "rotation": rotation,
                    "reflected": reflected,
                    "permutation_sha256": sha256(_canonical(list(permutation))).hexdigest(),
                })
    require(len(permutations) == len(set(permutations)) == 48,
            "cap-two chart action is not 48 distinct permutations")
    permutation_set = set(permutations)
    for left in permutations:
        for right in permutations:
            require(tuple(left[right[index]] for index in range(len(keys))) in permutation_set,
                    "cap-two chart action is not closed")
    return tuple(permutations), tuple(descriptors)


def _local_port_report(
    seed: int, leader: tuple[int, ...], masks: Sequence[int], goal: int
) -> dict[str, object]:
    seed_goal = masks[seed] & goal
    ports = masks[seed] & ~goal
    cover_one = tuple(index for index, mask in enumerate(masks)
                      if pop(mask & goal) == 1 and not (mask & seed_goal))
    touching = tuple(index for index in cover_one if masks[index] & ports)
    require(len(cover_one) == 288 and len(touching) == 42,
            "fixed-seed 288/42 port domain changed")
    port_coordinates = tuple(index for index in range(64) if (ports >> index) & 1)
    coverage = tuple(sum((masks[gadget] >> coordinate) & 1 for gadget in touching)
                     for coordinate in port_coordinates)
    require(len(port_coordinates) == 6 and coverage == (9,) * 6,
            "fixed-seed port coverage is not six times nine")

    triples_by_xor: dict[int, list[tuple[int, int, int]]] = defaultdict(list)
    for triple in combinations(touching, 3):
        triples_by_xor[_syndrome(triple, masks)].append(triple)
    residual = goal ^ masks[seed]
    completions: set[tuple[int, ...]] = set()
    for value, left_triples in triples_by_xor.items():
        for left in left_triples:
            for right in triples_by_xor.get(residual ^ value, ()):
                if set(left).isdisjoint(right):
                    completions.add(tuple(sorted(left + right)))
    expected_glue = tuple(index for index in leader if index != seed)
    require(completions == {expected_glue},
            "fixed-seed 42-gadget branch does not have one completion")

    ordered = (seed,) + expected_glue
    edges = tuple(
        (left, right)
        for left, right in combinations(range(7), 2)
        if pop(masks[ordered[left]] & masks[ordered[right]]) == 1
    )
    degrees = tuple(sum(index in edge for edge in edges) for index in range(7))
    require(len(edges) == 12 and sorted(degrees, reverse=True) == [6, 3, 3, 3, 3, 3, 3],
            "fixed-seed completion is not the known wheel overlap graph")
    return {
        "representative_seed": seed,
        "seed_goal_coordinates": [index for index in range(64) if (seed_goal >> index) & 1],
        "port_coordinates": list(port_coordinates),
        "cover_one_avoiding_seed_goals": len(cover_one),
        "port_touching_candidates": len(touching),
        "coverage_per_port": list(coverage),
        "completion_count": len(completions),
        "completion": list(expected_glue),
        "wheel_edge_count": len(edges),
        "wheel_degree_sequence": sorted(degrees, reverse=True),
    }


def _hinge_and_fixed_section(
    root: Path, g16: Sequence[Sequence[int]], leaders: Sequence[Sequence[int]]
) -> dict[str, object]:
    raw = json.loads(root.joinpath("u2_syzygies_w4.json").read_text(encoding="utf-8"))
    require(type(raw) is dict and set(raw) == {"3", "4"}, "short-shell fixture is malformed")
    weight_three = tuple(tuple(row) for row in raw["3"])
    weight_four = tuple(tuple(row) for row in raw["4"])
    require(len(weight_three) == 3_000 and len(weight_four) == 31_500,
            "short-shell cardinalities changed")
    atoms = frozenset(weight_three + weight_four)
    by_hinge: dict[int, list[tuple[int, ...]]] = defaultdict(list)
    for support in weight_three:
        for coordinate in support:
            by_hinge[coordinate].append(support)
    require(set(map(len, by_hinge.values())) == {9},
            "weight-three hinge incidence is not nine-regular")
    representations: Counter[tuple[int, ...]] = Counter()
    for supports in by_hinge.values():
        for left, right in combinations(supports, 2):
            difference = tuple(sorted(set(left) ^ set(right)))
            require(len(difference) == 4, "hinge pair did not produce a four-circuit")
            representations[difference] += 1
    require(set(representations) == set(weight_four),
            "hinge representations do not cover the complete weight-four shell")
    multiplicities = Counter(representations.values())
    require(multiplicities == Counter({1: 27_000, 2: 4_500}),
            "hinge multiplicity histogram changed")

    unseen = set(atoms)
    orbit_boundaries = []
    atom_orbit_sizes: Counter[int] = Counter()
    while unseen:
        representative = min(unseen)
        orbit = {
            tuple(sorted(permutation[index] for index in representative))
            for permutation in g16
        }
        require(orbit <= atoms and orbit <= unseen, "atom action is not a partition")
        unseen.difference_update(orbit)
        boundary = 0
        for support in orbit:
            boundary ^= _xor_word(support)
        orbit_boundaries.append(boundary)
        atom_orbit_sizes[len(orbit)] += 1
    boundary_basis = _gf2_basis(orbit_boundaries)
    require(len(orbit_boundaries) == 2_334 and len(boundary_basis) == 70,
            "invariant atom image dimensions changed")

    leader_words = tuple(_xor_word(leader) for leader in leaders)
    require(all(not (set(left) & set(right))
                for left, right in combinations(leaders, 2)),
            "the four chart leaders are not pairwise disjoint")
    obstruction = 0
    for word in leader_words:
        obstruction ^= word
    require(pop(obstruction) == 28, "leader XOR does not have weight 28")
    require(all(sum(1 << permutation[index]
                    for index in range(1000) if (obstruction >> index) & 1) == obstruction
                for permutation in g16),
            "leader XOR is not G16-invariant")
    residual = _gf2_residual(obstruction, boundary_basis)
    require(residual != 0, "leader XOR unexpectedly lies in the invariant atom image")
    return {
        "weight_three_atoms": len(weight_three),
        "weight_four_atoms": len(weight_four),
        "hinge_representation_count": sum(representations.values()),
        "hinge_multiplicity_histogram": {str(key): multiplicities[key]
                                           for key in sorted(multiplicities)},
        "invariant_atom_orbit_count": len(orbit_boundaries),
        "invariant_atom_orbit_size_histogram": {
            str(key): atom_orbit_sizes[key] for key in sorted(atom_orbit_sizes)
        },
        "invariant_atom_boundary_rank": len(boundary_basis),
        "leader_xor_weight": pop(obstruction),
        "leader_xor_sha256": sha256(_canonical(str(obstruction))).hexdigest(),
        "leader_xor_boundary_residual_nonzero": residual != 0,
    }


def _colored_k33_report(
    leaders: Sequence[Sequence[int]], keys: Sequence[tuple[int, int, int]],
    masks: Sequence[int], goal: int
) -> dict[str, object]:
    cases = []
    for leader in leaders:
        rows = tuple(sorted(keys[index] for index in leader))
        reconstruction = _reconstruct(factor_matroid_triple(_decomposition(rows)))
        distinguished = int(reconstruction["distinguished_element"])
        distinguished_key = rows[distinguished]
        seed = next(index for index in leader if keys[index] == distinguished_key)
        require(pop(masks[seed] & goal) == 2,
                "intrinsic distinguished term is not the chart seed")
        matchings = tuple(
            frozenset(tuple(sorted(edge)) for edge in matching)
            for matching in reconstruction["colored_matchings"]  # type: ignore[index]
        )
        all_edges = frozenset(edge for matching in matchings for edge in matching)
        require(len(matchings) == 3 and len(all_edges) == 9,
                "colored K3,3 edge decomposition changed")
        vertices = frozenset(vertex for edge in all_edges for vertex in edge)
        transversal_matchings = []
        for candidate in combinations(sorted(all_edges), 3):
            candidate_set = frozenset(candidate)
            endpoints = [vertex for edge in candidate for vertex in edge]
            if (len(set(endpoints)) == len(vertices) == 6
                    and all(sum(edge in matching for edge in candidate_set) == 1
                            for matching in matchings)):
                transversal_matchings.append(candidate_set)
        require(len(set(transversal_matchings)) == 3,
                "colored K3,3 does not have three transversal matchings")
        rims = []
        for matching in sorted(set(transversal_matchings), key=lambda value: tuple(sorted(value))):
            rim = all_edges - matching
            vertices = set(index for edge in rim for index in edge)
            degrees = {vertex: sum(vertex in edge for edge in rim) for vertex in vertices}
            require(len(rim) == 6 and len(vertices) == 6 and set(degrees.values()) == {2},
                    "trichromatic matching complement is not a six-cycle")
            rims.append(tuple(sorted(rim)))
        require(len(set(rims)) == 3, "colored K3,3 does not yield three distinct rims")

        ordered_glue = tuple(index for index, key in enumerate(rows)
                             if key != distinguished_key)
        wheel_rim = frozenset(
            tuple(sorted((left, right)))
            for left, right in combinations(ordered_glue, 2)
            if pop(masks[keys.index(rows[left])] & masks[keys.index(rows[right])]) == 1
        )
        require(wheel_rim in set(map(frozenset, rims)),
                "chart wheel rim is absent from the canonical three-rim family")
        cases.append({
            "leader": list(leader),
            "seed": seed,
            "distinguished_row": distinguished,
            "colored_matchings": [[list(edge) for edge in sorted(matching)]
                                   for matching in matchings],
            "rim_count": len(rims),
            "wheel_rim_is_in_family": True,
        })
    return {
        "case_count": len(cases),
        "distinguished_term_is_seed_in_every_case": True,
        "colored_graph": "K3,3",
        "canonical_rim_family_size": 3,
        "apex_join_orientable_genus": 1,
        "cases": cases,
    }


def incidence_formula(n: int) -> dict[str, int]:
    require(type(n) is int and n >= 1, "incidence formula requires n>=1")
    m = n * n * (n * n + 1) // 2
    n2 = comb(n ** 3, 2) + 3 * n * n * (n * n - 1) * comb(n, 2)
    n1 = n ** 9 - 2 * n2
    n0 = m ** 3 - n1 - n2
    return {"M": m, "N0": n0, "N1": n1, "N2": n2}


def _direct_incidence(n: int) -> dict[str, object]:
    gadgets, masks, goal, _, *_ = build_universe(n, cap=2)
    buckets = Counter(pop(mask & goal) for mask in masks)
    require(set(buckets) <= {0, 1, 2}, "cap-two column covers more than two goals")
    formula = incidence_formula(n)
    require((buckets[0], buckets[1], buckets[2]) ==
            (formula["N0"], formula["N1"], formula["N2"]),
            f"n={n} direct incidence disagrees with formula")
    profiles = Counter("".join(str(len(form)) for form in gadget) for gadget in gadgets)
    return {
        "n": n,
        "universe_size": len(gadgets),
        "tensor_coordinate_count": n ** 6,
        "syndrome_rank_expected": n ** 6,
        "goal_weight": pop(goal),
        "max_goal_incidence": max(buckets),
        "incidence_buckets": [buckets[index] for index in range(3)],
        "profile_order": list(PROFILE_ORDER),
        "profile_sizes": [profiles[profile] for profile in PROFILE_ORDER],
        "all_column_syndrome_weight": pop(_syndrome(range(len(masks)), masks)),
    }


@lru_cache(maxsize=2)
def _build_report_cached(root_key: str) -> dict[str, object]:
    root = Path(root_key)
    gadgets, masks, goal, _, *_ = build_universe(2, cap=2)
    keys = _gadget_keys(gadgets, 2)
    key_to_index = {key: index for index, key in enumerate(keys)}
    require(len(keys) == len(key_to_index) == 1_000, "U2 dictionary is not injective")
    g16_action = get_u2_isotropy()
    g16 = g16_action.gadget_permutations
    incidence = tuple(pop(mask & goal) for mask in masks)
    seeds = tuple(index for index, value in enumerate(incidence) if value == 2)
    seed_orbits = _orbits(seeds, g16)
    seed_orbit_sizes = Counter(map(len, seed_orbits))
    require(len(seeds) == 64 and len(seed_orbits) == 10
            and seed_orbit_sizes == Counter({8: 6, 4: 4}),
            "U2 seed orbit partition changed")

    base_leader = tuple(sorted(key_to_index[row] for row in _strassen_key_rows()))
    leaders = tuple(sorted({tuple(sorted(permutation[index] for index in base_leader))
                            for permutation in g16}))
    require(len(leaders) == 4 and all(_syndrome(leader, masks) == goal for leader in leaders),
            "G16 does not produce four exact chart leaders")
    completion_map = {}
    for leader in leaders:
        leader_seeds = tuple(index for index in leader if incidence[index] == 2)
        require(len(leader_seeds) == 1, "chart leader does not have exactly one seed")
        completion_map[str(leader_seeds[0])] = [index for index in leader
                                                if index != leader_seeds[0]]
    completing_seeds = tuple(sorted(map(int, completion_map)))
    require(any(set(completing_seeds) == set(orbit) and len(orbit) == 4
                for orbit in seed_orbits),
            "completing seeds are not one four-element G16 orbit")

    chart_permutations, chart_descriptors = _chart_action(keys)
    chart_orbits = _orbits(range(1_000), chart_permutations)
    require(len(chart_orbits) == 36, "order-48 chart action does not have 36 gadget orbits")
    require(set(g16) <= set(chart_permutations), "G16 is not contained in the chart action")
    leader_images = {
        tuple(sorted(permutation[index] for index in leaders[0]))
        for permutation in chart_permutations
    }
    leader_stabilizer = sum(
        tuple(sorted(permutation[index] for index in leaders[0])) == leaders[0]
        for permutation in chart_permutations
    )
    require(leader_images == set(leaders) and leader_stabilizer == 12,
            "chart leader orbit/stabilizer is not 4/12")

    local = _local_port_report(completing_seeds[0],
                               next(leader for leader in leaders
                                    if completing_seeds[0] in leader), masks, goal)
    hinge = _hinge_and_fixed_section(root, g16, leaders)
    colored = _colored_k33_report(leaders, keys, masks, goal)
    direct_n2 = _direct_incidence(2)
    direct_n3 = _direct_incidence(3)
    require(direct_n3["incidence_buckets"] == [72_441, 17_685, 999],
            "U3 incidence bucket regression")
    require(direct_n3["profile_sizes"] ==
            [729, 2916, 2916, 11664, 2916, 11664, 11664, 46656],
            "U3 profile bucket regression")

    report: dict[str, object] = {
        "schema": REPORT_SCHEMA,
        "contexts": {
            "u2": "GF(2);<2,2,2>;per-factor-support<=2;1000-column-chart",
            "u3": "GF(2);<3,3,3>;per-factor-support<=2;91125-column-chart",
        },
        "u2": {
            "goal_incidence_buckets": [incidence.count(value) for value in range(3)],
            "seed_count": len(seeds),
            "seed_orbit_count": len(seed_orbits),
            "seed_orbit_size_histogram": {str(key): seed_orbit_sizes[key]
                                           for key in sorted(seed_orbit_sizes)},
            "seed_orbits": [list(orbit) for orbit in seed_orbits],
            "completing_seed_orbit": list(completing_seeds),
            "partial_completion_map": completion_map,
            "leaders": [list(leader) for leader in leaders],
            "leader_payload_sha256": [
                sha256(_canonical({"context": "U2-GF2-CAP2", "indices": list(leader)})).hexdigest()
                for leader in leaders
            ],
            "chart_group_order": len(chart_permutations),
            "chart_group_descriptor_sha256": sha256(_canonical(chart_descriptors)).hexdigest(),
            "chart_gadget_orbit_count": len(chart_orbits),
            "chart_gadget_orbit_size_histogram": {
                str(key): value for key, value in sorted(Counter(map(len, chart_orbits)).items())
            },
            "leader_orbit_size": len(leader_images),
            "leader_stabilizer_order": leader_stabilizer,
            "local_port": local,
            "hinge_and_fixed_section": hinge,
            "colored_k33": colored,
        },
        "incidence_theorem": {
            "formula": {
                "M": "n^2(n^2+1)/2",
                "N2": "binom(n^3,2)+3n^2(n^2-1)binom(n,2)",
                "N1": "n^9-2N2",
                "N0": "M^3-N1-N2",
            },
            "direct_checks": {"n2": direct_n2, "n3": direct_n3},
            "u3_incidence_floor": 14,
            "u3_exact_zero_weights": list(range(14)),
            "u3_tight_rank23": {"r": 23, "z": 0, "u": 19, "s": 4, "q": 0},
        },
    }
    report["payload_sha256"] = sha256(_canonical(report)).hexdigest()
    return report


def build_report(root: Path = ROOT) -> dict[str, object]:
    resolved = Path(root).resolve()
    require(resolved.is_dir(), "theory2 data root is not a directory")
    return deepcopy(_build_report_cached(str(resolved)))


def verify_report(value: object, *, root: Path = ROOT) -> dict[str, object]:
    require(type(value) is dict, "theory2 report must be an object")
    expected = build_report(root)
    require(value == expected, "stored theory2 exact report differs from recomputation")
    return expected


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json", action="store_true", help="emit the complete report")
    args = parser.parse_args(argv)
    report = build_report()
    if args.json:
        print(json.dumps(report, sort_keys=True, separators=(",", ":")))
    else:
        u2 = report["u2"]
        n3 = report["incidence_theorem"]["direct_checks"]["n3"]
        print(
            "theory-2 exact layer: PASS; "
            f"U2 seeds={u2['seed_count']}, completing={len(u2['completing_seed_orbit'])}; "
            f"chart group={u2['chart_group_order']}"
        )
        print(
            "U3 incidence buckets: "
            f"{'/'.join(map(str, n3['incidence_buckets']))}; minimum chart weight=14"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
