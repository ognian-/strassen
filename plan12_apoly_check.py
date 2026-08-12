#!/usr/bin/env python3
"""Optional read-only NumPy/NetworkX/SymPy controls for Plan 12.

Run this file in Environment A from
``/home/ogi/github/poly_complex/SETUP.md``::

    /home/ogi/miniforge3/bin/conda run --no-capture-output -n apoly \
      python -B plan12_apoly_check.py

The checker rebuilds its literal masks from the inherited Plan-11 census and
the complete zero-port buffer catalog.  It does not consume the production
Plan-12 bitset index as an oracle, writes no files, and adds no dependency to
the standard-library solver.  NumPy owns a packed-``uint64`` distance route,
NetworkX owns bounded incidence/pair graphs, and SymPy owns exact overlap
generating coefficients.
"""

from __future__ import annotations

from collections import Counter
from functools import lru_cache
from itertools import combinations
import json
from typing import Iterable, Sequence

try:  # Optional by design in the standard-library solver environment.
    import networkx as nx
    import numpy as np
    import sympy as sp
except ModuleNotFoundError:  # pragma: no cover - exercised outside apoly.
    nx = None
    np = None
    sp = None

from u3_branch import stable_digest
from u3_j1m7_buffers import root_buffer_catalog
from u3_plan11_core import Plan11CoreCensus, plan11_core_census


PACKED_WORDS = 12
CELL_COUNT = 729
RADIUS = 11
ODD_DISTANCE_BANDS = (1, 3, 5, 7, 9, 11)


class Plan12ApolyCheckError(RuntimeError):
    """An independent Plan-12 route disagreed with literal mathematics."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise Plan12ApolyCheckError(message)


def _require_apoly() -> None:
    _require(
        np is not None and nx is not None and sp is not None,
        "run this checker inside the existing read-only apoly environment",
    )


def _mask_cells(mask: int) -> tuple[int, ...]:
    _require(type(mask) is int and mask >= 0, "literal mask is malformed")
    output = []
    value = mask
    while value:
        bit = value & -value
        output.append(bit.bit_length() - 1)
        value ^= bit
    return tuple(output)


def _pack_masks(masks: Sequence[int]):
    """Pack arbitrary 729-bit Python integers into canonical uint64 rows."""

    _require_apoly()
    rows = np.zeros((len(masks), PACKED_WORDS), dtype=np.uint64)
    word_mask = (1 << 64) - 1
    for row, mask in enumerate(masks):
        _require(type(mask) is int and 0 <= mask < (1 << CELL_COUNT),
                 "packed mask lies outside the 729-cell universe")
        for word in range(PACKED_WORDS):
            rows[row, word] = (mask >> (64 * word)) & word_mask
    return rows


def _packed_xor_popcounts(left_mask: int, right_masks: Sequence[int]):
    """Vectorized literal Hamming distances through packed uint64 XOR."""

    _require_apoly()
    left = _pack_masks((left_mask,))[0]
    right = _pack_masks(tuple(right_masks))
    return np.bitwise_count(np.bitwise_xor(right, left)).sum(
        axis=1, dtype=np.uint16,
    )


def _packed_and_popcounts(left_mask: int, right_masks: Sequence[int]):
    """Vectorized literal overlaps through packed uint64 intersection."""

    _require_apoly()
    left = _pack_masks((left_mask,))[0]
    right = _pack_masks(tuple(right_masks))
    return np.bitwise_count(np.bitwise_and(right, left)).sum(
        axis=1, dtype=np.uint16,
    )


def _compatible_rows(root_ordinal: int, used_goals: Iterable[int]):
    catalog = root_buffer_catalog(root_ordinal)
    used = frozenset(used_goals)
    return tuple(
        buffer for buffer in catalog.buffers if buffer.goal not in used
    )


def _sympy_overlap_polynomial(
    residual_mask: int,
    buffers: Sequence[object],
):
    """Return ``sum_b x^|rho cap b| y^|b|`` from literal cell sets."""

    _require_apoly()
    x, y = sp.symbols("x y")
    residual = frozenset(_mask_cells(residual_mask))
    coefficients = Counter()
    for buffer in buffers:
        cells = frozenset(buffer.junk_cells)
        _require(len(cells) == buffer.mask_size,
                 "buffer mask-size annotation changed")
        coefficients[(len(residual & cells), len(cells))] += 1
    return sp.Poly.from_dict(coefficients, gens=(x, y), domain=sp.ZZ)


def _literal_shadow_control(
    root_ordinal: int,
    census: Plan11CoreCensus,
) -> dict[str, object]:
    """Reconstruct one complete real-root distance table independently.

    A shadow is ``(U,rho)``; profiles and ``nu_222`` are deliberately merged
    before the packed query.  Concrete multiplicities are retained as exact
    weights.  SymPy recomputes overlap coefficients for one deterministic
    shadow, while NumPy computes all literal distances and overlaps.
    """

    _require_apoly()
    _require(census.complete_root and census.root_ordinal == root_ordinal,
             "independent real-root control requires one complete census")
    shadow_multiplicity: Counter[tuple[tuple[int, ...], int]] = Counter()
    for bucket in census.buckets:
        shadow_multiplicity[(bucket.used_goals, bucket.rho_mask)] += (
            bucket.multiplicity
        )

    catalog = root_buffer_catalog(root_ordinal)
    buffers = catalog.buffers
    buffer_masks = tuple(buffer.junk_mask for buffer in buffers)
    packed_buffers = _pack_masks(buffer_masks)
    buffer_sizes = np.asarray(
        [buffer.mask_size for buffer in buffers], dtype=np.int16
    )
    goal_ordinal = {
        goal: ordinal for ordinal, goal in enumerate(catalog.unmatched_goals)
    }
    buffer_goal_bits = np.asarray(
        [1 << goal_ordinal[buffer.goal] for buffer in buffers],
        dtype=np.uint16,
    )

    incidence_counts = Counter()
    concrete_counts = Counter()
    overlap_counts = Counter()
    precursor_rows = []
    minimum = None
    minimum_witness = None
    first_sympy = None

    shadows = tuple(sorted(shadow_multiplicity.items()))
    # Packing the complete catalog once is essential: independently packing
    # 3--4k compatible masks for every one of thousands of shadows would
    # spend most of the check in Python integer conversion.  Thirty-two
    # shadows keep the broadcast working set bounded while preserving the
    # literal route.
    batch_size = 32
    for batch_start in range(0, len(shadows), batch_size):
        batch = shadows[batch_start:batch_start + batch_size]
        rho_masks = tuple(key[1] for key, _ in batch)
        packed_rho = _pack_masks(rho_masks)
        distances = np.bitwise_count(np.bitwise_xor(
            packed_rho[:, None, :], packed_buffers[None, :, :]
        )).sum(axis=2, dtype=np.uint16)
        overlaps = np.bitwise_count(np.bitwise_and(
            packed_rho[:, None, :], packed_buffers[None, :, :]
        )).sum(axis=2, dtype=np.uint16)
        rho_weights = np.asarray(
            [mask.bit_count() for mask in rho_masks], dtype=np.int16
        )
        _require(np.array_equal(
            distances.astype(np.int16),
            rho_weights[:, None] + buffer_sizes[None, :]
            - 2 * overlaps.astype(np.int16),
        ), "packed distance and overlap routes disagree")

        for row_ordinal, ((used_goals, rho_mask), multiplicity) in enumerate(
            batch
        ):
            used_goal_mask = sum(1 << goal_ordinal[goal]
                                 for goal in used_goals)
            compatible = (buffer_goal_bits & used_goal_mask) == 0
            compatible_indices = np.flatnonzero(compatible)
            row_distances = distances[row_ordinal, compatible]
            row_overlaps = overlaps[row_ordinal, compatible]
            row_sizes = buffer_sizes[compatible]
            counts = np.bincount(row_distances, minlength=32)
            for distance in np.flatnonzero(counts):
                count = int(counts[distance])
                incidence_counts[int(distance)] += count
                concrete_counts[int(distance)] += count * multiplicity
            codes, code_counts = np.unique(
                row_sizes * 32 + row_overlaps.astype(np.int16),
                return_counts=True,
            )
            for code, count in zip(codes, code_counts):
                size, overlap = divmod(int(code), 32)
                overlap_counts[(rho_mask.bit_count(), size, overlap)] += int(count)

            if first_sympy is None and compatible_indices.size:
                compatible_buffers = tuple(
                    buffers[int(index)] for index in compatible_indices
                )
                polynomial = _sympy_overlap_polynomial(
                    rho_mask, compatible_buffers,
                )
                literal_overlaps = tuple(
                    (rho_mask & buffer.junk_mask).bit_count()
                    for buffer in compatible_buffers
                )
                buffers_for_polynomial = compatible_buffers
            else:
                polynomial = None

            if polynomial is not None:
                x, y = polynomial.gens
                expected = Counter(
                    (overlap, buffer.mask_size)
                    for overlap, buffer in zip(
                        literal_overlaps, buffers_for_polynomial
                    )
                )
                coefficients = {
                    (overlap, size): int(polynomial.coeff_monomial(
                        x ** overlap * y ** size
                    ))
                    for overlap, size in expected
                }
                _require(coefficients == dict(expected),
                         "SymPy overlap-generating coefficients disagree")
                _require(sum(coefficients.values())
                         == len(buffers_for_polynomial),
                         "overlap polynomial lost compatible buffers")
                first_sympy = {
                    "used_goals": list(used_goals),
                    "residual_weight": rho_mask.bit_count(),
                    "compatible_buffer_count": len(buffers_for_polynomial),
                    "coefficient_count": len(coefficients),
                    "evaluation_at_one": sum(coefficients.values()),
                    "polynomial_sha256": stable_digest({
                        "terms": [
                            [overlap, size, coefficient]
                            for (overlap, size), coefficient in sorted(
                                coefficients.items()
                            )
                        ]
                    }),
                }

            row_minimum = int(row_distances.min())
            if minimum is None or row_minimum < minimum:
                minimum = row_minimum
                local_index = int(np.argmin(row_distances))
                buffer = buffers[int(compatible_indices[local_index])]
                _require((rho_mask ^ buffer.junk_mask).bit_count() == minimum,
                         "packed minimum witness does not replay literally")
                minimum_witness = (
                    used_goals, rho_mask, buffer.goal, buffer.column,
                    buffer.junk_mask, minimum,
                )
            for global_index in compatible_indices[
                row_distances <= RADIUS
            ]:
                buffer = buffers[int(global_index)]
                distance = (rho_mask ^ buffer.junk_mask).bit_count()
                _require(distance <= RADIUS,
                         "packed candidate failed literal distance replay")
                precursor_rows.append((
                    used_goals, rho_mask, buffer.goal, buffer.column,
                    buffer.junk_mask, distance, multiplicity,
                ))

    candidate_graph = nx.Graph()
    for ordinal, row in enumerate(precursor_rows):
        shadow = ("S", row[0], row[1])
        buffer = ("B", row[2], row[3])
        candidate_graph.add_node(shadow, bipartite=0)
        candidate_graph.add_node(buffer, bipartite=1)
        candidate_graph.add_edge(shadow, buffer, ordinal=ordinal)
    _require(candidate_graph.number_of_edges() == len(precursor_rows),
             "NetworkX incidence graph collapsed literal candidate rows")

    pair_graph = nx.Graph()
    by_shadow = {}
    for row in precursor_rows:
        by_shadow.setdefault((row[0], row[1]), []).append(row)
    for key, rows in by_shadow.items():
        for left, right in combinations(rows, 2):
            if left[2] == right[2]:
                continue
            # Shadow identity is part of each node so a pair appearing over
            # two different residual shadows remains two mathematical rows.
            left_node = ("B", key, left[2], left[3])
            right_node = ("B", key, right[2], right[3])
            pair_graph.add_edge(left_node, right_node, shadow=key)

    enumerator = tuple(concrete_counts.get(distance, 0)
                       for distance in ODD_DISTANCE_BANDS)
    _require(sum(enumerator) == sum(
        concrete_counts[distance]
        for distance in concrete_counts if distance <= RADIUS
    ), "radius-11 enumerator omitted a compatible distance")
    return {
        "root_ordinal": root_ordinal,
        "shadow_count": len(shadow_multiplicity),
        "source_bucket_count": len(census.buckets),
        "concrete_core_multiplicity": sum(shadow_multiplicity.values()),
        "radius11_enumerator": list(enumerator),
        "radius11_shadow_buffer_incidence_count": len(precursor_rows),
        "radius11_concrete_incidence_count": sum(enumerator),
        "threshold18_minimum_distance": minimum,
        "minimum_witness": None if minimum_witness is None else {
            "used_goals": list(minimum_witness[0]),
            "rho_cells": list(_mask_cells(minimum_witness[1])),
            "buffer_goal": minimum_witness[2],
            "buffer_column": minimum_witness[3],
            "buffer_cells": list(_mask_cells(minimum_witness[4])),
            "distance": minimum_witness[5],
        },
        "distance_histogram": [
            [distance, incidence_counts[distance], concrete_counts[distance]]
            for distance in sorted(incidence_counts)
        ],
        "overlap_histogram": [
            [weight, size, overlap, count]
            for (weight, size, overlap), count in sorted(overlap_counts.items())
        ],
        "networkx_incidence_edges": candidate_graph.number_of_edges(),
        "networkx_distinct_goal_candidate_pair_edges": (
            pair_graph.number_of_edges()
        ),
        "sympy_overlap_control": first_sympy,
    }


@lru_cache(maxsize=4)
def literal_root_control(root_ordinal: int) -> dict[str, object]:
    """Run the independent packed route on one complete literal root."""

    _require(type(root_ordinal) is int and 0 <= root_ordinal < 7_633,
             "root ordinal lies outside the fixed-anchor atlas")
    return _literal_shadow_control(root_ordinal, plan11_core_census(root_ordinal))


def synthetic_two_sided_control() -> dict[str, object]:
    """Positive radius-11 control with an explicit two-sided buffer pair."""

    _require_apoly()
    # rho has weight 12.  Each weight-seven buffer overlaps rho in four cells,
    # hence both precursor distances are 12 + 7 - 2*4 = 11.  Their distinct
    # goals form the single allowed unordered candidate edge.
    rho = sum(1 << cell for cell in range(12))
    masks = (
        sum(1 << cell for cell in (0, 1, 2, 3, 20, 21, 22)),
        sum(1 << cell for cell in (4, 5, 6, 7, 20, 21, 22)),
        sum(1 << cell for cell in (8, 9, 10, 30, 31, 32, 33)),
    )
    goals = (101, 102, 101)
    distances = tuple(map(int, _packed_xor_popcounts(rho, masks)))
    overlaps = tuple(map(int, _packed_and_popcounts(rho, masks)))
    _require(distances == (11, 11, 13) and overlaps == (4, 4, 3),
             "synthetic radius boundary changed")

    graph = nx.Graph()
    shadow = ("S", 0)
    for index, (goal, distance) in enumerate(zip(goals, distances)):
        if distance <= RADIUS:
            graph.add_edge(shadow, ("B", goal, index), distance=distance)
    candidates = tuple(
        node for node in graph.neighbors(shadow) if node[0] == "B"
    )
    pair_graph = nx.Graph()
    for left, right in combinations(candidates, 2):
        if left[1] != right[1]:
            pair_graph.add_edge(left, right)
    _require(graph.degree(shadow) == 2 and pair_graph.number_of_edges() == 1,
             "synthetic two-sided candidate graph changed")

    x, y = sp.symbols("x y")
    polynomial = sp.Poly(sum(
        x ** overlap * y ** 7 for overlap in overlaps
    ), x, y, domain=sp.ZZ)
    _require(polynomial.coeff_monomial(x ** 4 * y ** 7) == 2
             and polynomial.coeff_monomial(x ** 3 * y ** 7) == 1,
             "synthetic SymPy overlap coefficients changed")
    return {
        "residual_weight": rho.bit_count(),
        "buffer_weights": [mask.bit_count() for mask in masks],
        "overlaps": list(overlaps),
        "distances": list(distances),
        "radius11_incidence_edges": graph.number_of_edges(),
        "distinct_goal_candidate_pair_edges": pair_graph.number_of_edges(),
        "overlap_coefficient_k4_s7": int(
            polynomial.coeff_monomial(x ** 4 * y ** 7)
        ),
        "two_sided_positive": True,
    }


def _production_comparison(independent: dict[str, object]) -> dict[str, object]:
    """Compare with the production API when it is present in this checkout."""

    try:
        from u3_plan12_precursor import root_precursor_report
    except (ImportError, ModuleNotFoundError):
        return {"available": False, "equal": None}

    production = root_precursor_report(independent["root_ordinal"])
    if hasattr(production, "to_data"):
        production = production.to_data()
    _require(type(production) is dict,
             "production precursor report is not a mapping")
    production_enumerator = production.get("radius11_enumerator")
    if production_enumerator is None:
        production_enumerator = production.get("truncated_enumerator")
    production_minimum = production.get("threshold18_minimum_distance")
    if production_minimum is None:
        production_minimum = production.get("minimum_threshold18_distance")
    _require(tuple(production_enumerator or ())
             == tuple(independent["radius11_enumerator"]),
             "production and packed radius-11 enumerators disagree")
    _require(production_minimum
             == independent["threshold18_minimum_distance"],
             "production and packed threshold-18 minima disagree")
    return {
        "available": True,
        "equal": True,
        "radius11_enumerator": list(production_enumerator),
        "threshold18_minimum_distance": production_minimum,
    }


def check_report(*, root_ordinal: int = 0) -> dict[str, object]:
    """Return the complete optional Plan-12 independent-check report."""

    _require_apoly()
    literal = literal_root_control(root_ordinal)
    synthetic = synthetic_two_sided_control()
    return {
        "kind": "plan12_apoly_independent_check",
        "environment": "apoly_read_only",
        "numpy_version": np.__version__,
        "networkx_version": nx.__version__,
        "sympy_version": sp.__version__,
        "packed_uint64_words": PACKED_WORDS,
        "cell_count": CELL_COUNT,
        "radius": RADIUS,
        "literal_root_control": literal,
        "synthetic_two_sided_control": synthetic,
        "production_comparison": _production_comparison(literal),
        "neighbor_repository_writes": False,
        "environment_mutations": False,
        "core_solver_dependency_added": False,
        "repeated_port_h8_started": False,
    }


def main() -> None:
    print(json.dumps(check_report(), sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
