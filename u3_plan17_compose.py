"""Exact three-seed bridge and fixed-support absorption for Plan 17.

The campaign is deliberately finite.  It enumerates the two raw triple lanes
declared by ``plan-17.md``, derives their decorated root-stabilizer orbits, and
submits every orbit representative to the permanent fixed-support closure.
Every raw core is also checked for the literal uncovered relative boundary,
so no negative result is inferred from orbit counting alone.
"""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from functools import lru_cache
from itertools import combinations
from typing import Iterable

from plan14_records import SparseEntries, add_sparse
from tensor_scheme import RankOneTerm
from u3_anchor import fixed_anchor
from u3_branch import stable_digest
from u3_compiler import compile_columns
from u3_flexible_lift import FLEXIBLE_PROFILES
from u3_plan14_blocks import coordinate_block26_control
from u3_plan14_molecules import (
    OpenSeedMolecule, open_seed_molecules, singleton_index_by_goal,
)
from u3_plan15_absorption import (
    FixedSupportClosureRequest, attempt_fixed_support_closure,
)
from u3_plan17_orbits import derive_root_stabilizer
from u3_search import decomposition_from_indices
from u3_symmetry import goal_cells
from exact_linalg import Z


OBSERVED_SEEDS = (19_419, 53_344, 23_381)
EXPECTED_OBSERVED_SATURATION = 18
EXPECTED_LOW_SEEDS = 45
EXPECTED_OBSERVED_TRIPLES = 396
EXPECTED_MIXED_TRIPLES = 10_134
EXPECTED_OBSERVED_ORBITS = 68
EXPECTED_MIXED_ORBITS = 1_689
EXPECTED_TOTAL_TRIPLES = 10_530
EXPECTED_TOTAL_ORBITS = 1_757


class Plan17ComposeError(ValueError):
    """A three-seed core or its exact finite accounting changed."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise Plan17ComposeError(message)


@dataclass(frozen=True, slots=True)
class ThreeSeedCore:
    """One literal 23-support open core from three disjoint seed pairs."""

    lane: str
    seed_indices: tuple[int, int, int]
    goal_pairs: tuple[tuple[int, int], tuple[int, int], tuple[int, int]]
    removed_singletons: tuple[int, ...]
    support_indices: tuple[int, ...]
    known_indices: tuple[int, ...]
    boundary_entries: SparseEntries
    private_zero_target_cells: tuple[tuple[int, int, int], ...]
    first_uncovered_boundary_cell: int
    core_id: str

    def __post_init__(self) -> None:
        _require(self.lane in {"observed_orbit_triple", "mixed_high_low_low"},
                 "three-seed core has an unknown lane")
        _require(
            self.seed_indices == tuple(sorted(set(self.seed_indices)))
            and len(self.seed_indices) == 3,
            "three-seed core does not bind three distinct sorted seeds",
        )
        _require(
            self.goal_pairs == tuple(sorted(self.goal_pairs))
            and len({goal for pair in self.goal_pairs for goal in pair}) == 6,
            "three-seed core goal pairs are not disjoint and canonical",
        )
        _require(
            self.removed_singletons == tuple(sorted(set(
                self.removed_singletons
            ))) and len(self.removed_singletons) == 6,
            "three-seed core does not remove six distinct singletons",
        )
        _require(
            self.support_indices == tuple(sorted(set(self.support_indices)))
            and len(self.support_indices) == 23,
            "three-seed core is not a distinct 23-support word",
        )
        _require(
            self.known_indices == tuple(sorted(set(self.known_indices)))
            and len(self.known_indices) == 10
            and set(self.known_indices) <= set(self.support_indices),
            "three-seed core known factor locus is not anchor-seven plus seeds",
        )
        records = compile_columns()
        targets = set(goal_cells())
        expected_private = tuple(sorted(
            (cell, coefficient, owners[0])
            for cell, coefficient in self.boundary_entries
            for owners in (tuple(
                index for index in self.support_indices
                if cell in records[index].box_cells
            ),)
            if cell not in targets and coefficient == 1
            and len(owners) == 1 and owners[0] in self.seed_indices
        ))
        _require(bool(self.boundary_entries)
                 and self.private_zero_target_cells == expected_private
                 and len(expected_private) == len(self.boundary_entries)
                 and self.first_uncovered_boundary_cell
                 == self.private_zero_target_cells[0][0],
                 "three-seed core lost its private open-boundary obstruction")
        _require(type(self.core_id) is str and len(self.core_id) == 64,
                 "three-seed core ID is malformed")

    def to_data(self) -> dict[str, object]:
        return {
            "kind": "plan17_three_seed_open_core",
            "lane": self.lane,
            "seed_indices": list(self.seed_indices),
            "goal_pairs": [list(pair) for pair in self.goal_pairs],
            "removed_singletons": list(self.removed_singletons),
            "support_indices": list(self.support_indices),
            "known_indices": list(self.known_indices),
            "boundary_entries": [list(row) for row in self.boundary_entries],
            "boundary_size": len(self.boundary_entries),
            "private_zero_target_cells": [
                list(row) for row in self.private_zero_target_cells
            ],
            "private_seed_obstruction_count": len(
                self.private_zero_target_cells
            ),
            "first_uncovered_boundary_cell": (
                self.first_uncovered_boundary_cell
            ),
            "weight": 23,
            "deficit": 3,
            "goal_pair_count": 3,
            "open_not_algorithm": True,
            "same_support_word_excluded_over_q": True,
            "core_id": self.core_id,
        }


@dataclass(frozen=True, slots=True)
class ThreeSeedCampaign:
    """Raw cores, orbit representatives, exact absorption rows, and report."""

    cores: tuple[ThreeSeedCore, ...]
    orbit_representatives: tuple[ThreeSeedCore, ...]
    orbit_sizes: tuple[tuple[str, int], ...]
    absorption_rows: tuple[dict[str, object], ...]
    report: dict[str, object]


def _catalogs() -> tuple[
    dict[int, OpenSeedMolecule], frozenset[int], frozenset[int],
]:
    molecules = {row.seed_index: row for row in open_seed_molecules()}
    group = derive_root_stabilizer()
    root = set(coordinate_block26_control().indices)
    _require(len(group) == 6 and all(
        {element.column_image(column) for column in root} == root
        for element in group
    ), "declared signed-anchor action does not preserve the literal root word")
    observed = frozenset(
        element.column_image(seed)
        for seed in OBSERVED_SEEDS for element in group
    )
    low = frozenset(
        row.seed_index for row in molecules.values()
        if row.edge_distance == 1 and row.curvature == 1
    )
    _require(len(observed) == EXPECTED_OBSERVED_SATURATION
             and len(low) == EXPECTED_LOW_SEEDS and not (observed & low),
             "observed/low seed catalog populations changed")
    _require(all(seed in molecules for seed in observed | low),
             "seed orbit left the primitive molecule catalog")
    return molecules, observed, low


def _goals_disjoint(
    seeds: Iterable[int], molecules: dict[int, OpenSeedMolecule],
) -> bool:
    values = tuple(seeds)
    goals = tuple(
        goal for seed in values for goal in molecules[seed].goal_pair
    )
    return len(goals) == len(set(goals)) == 2 * len(values)


def _raw_triples() -> tuple[
    tuple[tuple[int, int, int], ...], tuple[tuple[int, int, int], ...],
]:
    molecules, observed, low = _catalogs()
    first = tuple(
        triple for triple in combinations(sorted(observed), 3)
        if _goals_disjoint(triple, molecules)
    )
    second = tuple(sorted({
        tuple(sorted((high, *pair)))
        for high in observed for pair in combinations(sorted(low), 2)
        if _goals_disjoint((high, *pair), molecules)
    }))
    _require(len(first) == EXPECTED_OBSERVED_TRIPLES
             and len(second) == EXPECTED_MIXED_TRIPLES
             and not (set(first) & set(second)),
             "declared three-seed raw populations changed")
    return first, second


def _canonical_seed_terms(indices: tuple[int, ...]) -> dict[int, RankOneTerm]:
    decomposition = decomposition_from_indices(indices, ring=Z)
    return dict(zip(indices, decomposition.terms))


def _make_core(
    lane: str, seeds: tuple[int, int, int],
    molecules: dict[int, OpenSeedMolecule],
) -> ThreeSeedCore:
    root = set(coordinate_block26_control().indices)
    singleton_map = singleton_index_by_goal()
    pairs = tuple(sorted(molecules[seed].goal_pair for seed in seeds))
    removed = tuple(sorted(singleton_map[goal]
                           for pair in pairs for goal in pair))
    support = tuple(sorted((root - set(removed)) | set(seeds)))
    anchor_indices = fixed_anchor().indices
    known = tuple(sorted(anchor_indices + seeds))
    boundary = add_sparse(*(molecules[seed].boundary_entries for seed in seeds))
    records = compile_columns()
    flexible = tuple(index for index in support if index not in set(known))
    _require(len(support) == 23 and len(flexible) == 13
             and all(records[index].profile in FLEXIBLE_PROFILES
                     for index in flexible),
             "three-seed support is not anchor+seeds+flexible-singleton fringe")
    target_cells = set(goal_cells())
    incidence = {
        cell: tuple(sorted(index for index in support
                           if cell in records[index].box_cells))
        for cell, coefficient in boundary if coefficient
    }
    private = tuple(sorted(
        (cell, coefficient, incidence[cell][0])
        for cell, coefficient in boundary
        if cell not in target_cells and coefficient == 1
        and len(incidence[cell]) == 1
        and incidence[cell][0] in set(seeds)
    ))
    _require(tuple(cell for cell, _, _ in private)
             == tuple(cell for cell, coefficient in boundary if coefficient),
             "an open boundary cell is not private to one selected seed")
    payload = {
        "schema": "plan17_three_seed_open_core_v1",
        "lane": lane,
        "seeds": list(seeds),
        "goal_pairs": [list(pair) for pair in pairs],
        "removed_singletons": list(removed),
        "support": list(support),
        "known": list(known),
        "boundary": [list(row) for row in boundary],
        "private_zero_target_cells": [list(row) for row in private],
    }
    return ThreeSeedCore(
        lane, seeds, pairs, removed, support, known, boundary,
        private, private[0][0], stable_digest(payload),
    )


def _orbit_key(seeds: tuple[int, int, int]) -> tuple[int, int, int]:
    return min(
        tuple(sorted(element.column_image(seed) for seed in seeds))
        for element in derive_root_stabilizer()
    )


def _orbit_accounting(
    triples: tuple[tuple[int, int, int], ...],
) -> tuple[dict[tuple[int, int, int], tuple[tuple[int, int, int], ...]], tuple[int, ...]]:
    triple_set = set(triples)
    by_rep: dict[tuple[int, int, int], set[tuple[int, int, int]]] = {}
    fixed_counts = []
    for element in derive_root_stabilizer():
        fixed_counts.append(sum(
            tuple(sorted(element.column_image(seed) for seed in triple)) == triple
            for triple in triples
        ))
    for triple in triples:
        rep = _orbit_key(triple)
        orbit = {
            tuple(sorted(element.column_image(seed) for seed in triple))
            for element in derive_root_stabilizer()
        }
        _require(orbit <= triple_set,
                 "three-seed orbit left its declared raw lane")
        by_rep.setdefault(rep, set()).update(orbit)
    output = {
        rep: tuple(sorted(orbit)) for rep, orbit in sorted(by_rep.items())
    }
    _require(sum(fixed_counts) % 6 == 0
             and sum(fixed_counts) // 6 == len(output)
             and sum(len(orbit) for orbit in output.values()) == len(triples),
             "direct and Burnside three-seed orbit accounting disagree")
    return output, tuple(fixed_counts)


def closure_request(core: ThreeSeedCore) -> FixedSupportClosureRequest:
    """Bind every nonlinear factor of one literal three-seed open core."""

    anchor = fixed_anchor()
    known = dict(zip(anchor.indices, anchor.decomposition.terms))
    known.update(_canonical_seed_terms(core.seed_indices))
    _require(tuple(sorted(known)) == core.known_indices,
             "three-seed request known factors changed")
    return FixedSupportClosureRequest(
        core.core_id, 26, core.support_indices, core.known_indices,
        tuple(known[index] for index in core.known_indices),
        core.goal_pairs, 3,
    )


@lru_cache(maxsize=1)
def compile_three_seed_campaign() -> ThreeSeedCampaign:
    """Exhaust the declared raw lanes and all exact orbit representatives."""

    molecules, _, _ = _catalogs()
    observed, mixed = _raw_triples()
    observed_orbits, observed_fixed = _orbit_accounting(observed)
    mixed_orbits, mixed_fixed = _orbit_accounting(mixed)
    _require(len(observed_orbits) == EXPECTED_OBSERVED_ORBITS
             and len(mixed_orbits) == EXPECTED_MIXED_ORBITS,
             "three-seed orbit populations changed")

    cores = tuple(
        _make_core("observed_orbit_triple", triple, molecules)
        for triple in observed
    ) + tuple(
        _make_core("mixed_high_low_low", triple, molecules)
        for triple in mixed
    )
    by_seeds = {core.seed_indices: core for core in cores}
    representatives = tuple(
        by_seeds[rep] for rep in (*observed_orbits, *mixed_orbits)
    )
    orbit_sizes = tuple(
        (by_seeds[rep].core_id, len(orbit))
        for rep, orbit in (*observed_orbits.items(), *mixed_orbits.items())
    )
    _require(len(cores) == EXPECTED_TOTAL_TRIPLES
             and len(representatives) == EXPECTED_TOTAL_ORBITS
             and sum(size for _, size in orbit_sizes) == len(cores),
             "three-seed total/orbit expansion accounting changed")

    # Absorption is run on every decorated representative.  Every raw member
    # also receives the literal uncovered-boundary check in ``_make_core``;
    # the report does not turn this symmetry scheduling into a rank claim.
    rows = tuple(attempt_fixed_support_closure(closure_request(core))
                 for core in representatives)
    _require(all(row["status"] == "complete_fixed_core_negative"
                 and row["reason"]
                 == "zero flexible occurrences cannot absorb a residual"
                 and not row["rank23_presentation"] for row in rows),
             "three-seed representative absorption disposition changed")
    lane_counts = Counter(core.lane for core in cores)
    boundary_sizes = {
        lane: dict(sorted(Counter(
            len(core.boundary_entries) for core in cores if core.lane == lane
        ).items())) for lane in sorted(lane_counts)
    }
    report: dict[str, object] = {
        "kind": "plan17_three_seed_bridge_campaign",
        "status": "complete_declared_lanes_support_word_excluded",
        "observed_seed_saturation_count": EXPECTED_OBSERVED_SATURATION,
        "minimum_curvature_seed_count": EXPECTED_LOW_SEEDS,
        "raw_core_count": len(cores),
        "raw_lane_counts": dict(sorted(lane_counts.items())),
        "orbit_representative_count": len(representatives),
        "orbit_lane_counts": {
            "observed_orbit_triple": len(observed_orbits),
            "mixed_high_low_low": len(mixed_orbits),
        },
        "orbit_size_histogram": dict(sorted(Counter(
            size for _, size in orbit_sizes
        ).items())),
        "observed_burnside_fixed_counts": list(observed_fixed),
        "mixed_burnside_fixed_counts": list(mixed_fixed),
        "raw_boundary_size_histograms": boundary_sizes,
        "private_seed_obstruction_size_histograms": boundary_sizes,
        "all_boundary_cells_are_target_zero_private_seed_cells": True,
        "raw_private_obstructed_core_count": len(cores),
        "all_declared_support_words_excluded_by_private_cell": True,
        "support_word_exclusion_scope": (
            "these_10530_literal_exact_support_words_over_Q"
        ),
        "raw_uncovered_boundary_count": sum(
            bool(core.boundary_entries) for core in cores
        ),
        "absorption_queries_visited": len(rows),
        "absorption_rejection_histogram": dict(Counter(
            str(row["reason"]) for row in rows
        )),
        "rank23_presentation_count": 0,
        "all_raw_cores_are_open": True,
        "global_rank23_absence_claimed": False,
        "frontier": None,
        "core_set_sha256": stable_digest([
            core.to_data() for core in cores
        ]),
        "private_obstruction_set_sha256": stable_digest([
            [list(core.seed_indices), [list(row)
                                      for row in core.private_zero_target_cells]]
            for core in cores
        ]),
        "representative_set_sha256": stable_digest([
            core.core_id for core in representatives
        ]),
        "orbit_expansion_sha256": stable_digest(list(orbit_sizes)),
        "absorption_set_sha256": stable_digest(list(rows)),
    }
    report["campaign_sha256"] = stable_digest(report)
    return ThreeSeedCampaign(
        cores, representatives, orbit_sizes, rows, report,
    )


__all__ = [
    "EXPECTED_MIXED_ORBITS", "EXPECTED_MIXED_TRIPLES",
    "EXPECTED_OBSERVED_ORBITS", "EXPECTED_OBSERVED_TRIPLES",
    "EXPECTED_TOTAL_ORBITS", "EXPECTED_TOTAL_TRIPLES", "OBSERVED_SEEDS",
    "Plan17ComposeError", "ThreeSeedCampaign", "ThreeSeedCore",
    "closure_request", "compile_three_seed_campaign",
]
