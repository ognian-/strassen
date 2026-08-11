"""Fixed-corner compiler for Plan 8's strict anchored J.0 family."""

from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import dataclass
from functools import lru_cache
from itertools import combinations, product
from typing import Mapping

from exact_linalg import Z
from tensor_scheme import Decomposition, MatrixFormat, Tensor
from u3_branch import stable_digest
from u3_compiler import (
    ColumnRecord,
    cell_index,
    compile_columns,
    raw_dictionary,
    seed_pair_index,
)
from u3_flexible_lift import FLEXIBLE_PROFILES
from u3_symmetry import goal_cells, word_stabilizer


BASE_CORNER = ((0, 1), (0, 1), (0, 1))
EXPECTED_SPATIAL = {
    "pure": (1_000, 552, 384, 64),
    "junction": (26_000, 18_908, 6_688, 404),
    "margin": (64_125, 52_981, 10_613, 531),
}


class U3AnchorError(ValueError):
    """The fixed corner, anchor, residual graph, or boundary is malformed."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise U3AnchorError(message)


def _bits(cells: tuple[int, ...] | list[int] | set[int]) -> int:
    output = 0
    for cell in cells:
        output |= 1 << cell
    return output


@lru_cache(maxsize=1)
def base_corner_cells() -> tuple[int, ...]:
    """Return the 64 physical tensor cells of the top-left 2x2x2 chart."""

    entries = tuple(product(range(2), repeat=2))
    cells = tuple(sorted(cell_index(a, b, c)
                         for a in entries for b in entries for c in entries))
    _require(len(cells) == len(set(cells)) == 64,
             "base physical corner no longer has 64 cells")
    return cells


@lru_cache(maxsize=1)
def _base_corner_mask() -> int:
    return _bits(base_corner_cells())


def spatial_class(record: ColumnRecord) -> str:
    """Classify a complete box as pure, junction, or margin."""

    _require(type(record) is ColumnRecord, "spatial classification needs a column")
    corner_mask = _base_corner_mask()
    inside = record.expansion_mask & corner_mask
    if inside == record.expansion_mask:
        return "pure"
    if inside == 0:
        return "margin"
    return "junction"


@lru_cache(maxsize=1)
def corner_split_report() -> dict[str, object]:
    """Derive the complete fixed-corner spatial/incidence census."""

    counters = {name: Counter() for name in EXPECTED_SPATIAL}
    indices = {name: [] for name in EXPECTED_SPATIAL}
    junction_goal_location = Counter()
    corner_goals = set(goal_cells()) & set(base_corner_cells())
    for record in compile_columns():
        kind = spatial_class(record)
        counters[kind][record.goal_bucket] += 1
        indices[kind].append(record.index)
        if kind == "junction" and record.goal_bucket:
            inside_goals = sum(goal in corner_goals for goal in record.goal_pins)
            junction_goal_location[(record.goal_bucket, inside_goals)] += 1
        if kind == "margin":
            _require(not (set(record.goal_pins) & corner_goals),
                     "a margin box hits a corner goal")

    actual = {
        name: (len(indices[name]),) + tuple(counters[name][bucket]
                                            for bucket in range(3))
        for name in EXPECTED_SPATIAL
    }
    _require(actual == EXPECTED_SPATIAL,
             "fixed-corner spatial/incidence census changed")
    # Cross-check the 1000 pure columns against the existing typed embedding.
    from u3_moves import BASE_CORNER as MOVE_BASE_CORNER, corner_embedding

    _require(MOVE_BASE_CORNER == BASE_CORNER
             and set(indices["pure"]) == set(corner_embedding(BASE_CORNER)),
             "pure columns differ from the embedded U2 chart")
    _require(junction_goal_location == Counter({
        (1, 1): 4_856,
        (1, 0): 1_832,
        (2, 2): 60,
        (2, 1): 344,
    }), "junction goal-location census changed")
    return {
        "kind": "plan8_corner_split",
        "corner": [list(values) for values in BASE_CORNER],
        "corner_cell_count": len(base_corner_cells()),
        "classes": {
            name: {
                "columns": actual[name][0],
                "goal_buckets": list(actual[name][1:]),
                "index_sha256": stable_digest(indices[name]),
            }
            for name in ("pure", "junction", "margin")
        },
        "junction_goal_location": {
            "one_goal_inside": junction_goal_location[(1, 1)],
            "one_goal_outside": junction_goal_location[(1, 0)],
            "two_goals_inside": junction_goal_location[(2, 2)],
            "one_inside_one_outside": junction_goal_location[(2, 1)],
        },
    }


@dataclass(frozen=True, slots=True)
class FixedAnchor:
    """The exact seven-term Strassen point embedded in the base corner."""

    indices: tuple[int, ...]
    decomposition: Decomposition
    corner_stabilizer_order: int
    support_stabilizer_order: int
    anchor_sha256: str

    def __post_init__(self) -> None:
        _require(len(self.indices) == 7
                 and self.indices == tuple(sorted(set(self.indices))),
                 "fixed anchor is not seven distinct canonical columns")
        _require(type(self.decomposition) is Decomposition
                 and self.decomposition.slot_count == 7,
                 "fixed anchor decomposition has the wrong size")
        _require(self.corner_stabilizer_order == 48
                 and self.support_stabilizer_order == 12,
                 "fixed anchor stabilizer calibration changed")
        _require(type(self.anchor_sha256) is str and len(self.anchor_sha256) == 64,
                 "fixed anchor digest is malformed")

    def to_data(self) -> dict[str, object]:
        return {
            "kind": "plan8_fixed_anchor",
            "indices": list(self.indices),
            "anchor_sha256": self.anchor_sha256,
            "corner_stabilizer_order": self.corner_stabilizer_order,
            "support_stabilizer_order": self.support_stabilizer_order,
            "coefficient_point_stabilizer": "not_computed_not_used",
            "equations_checked": 729,
            "corner_goal_count": 8,
            "exterior_coefficients_nonzero": 0,
        }


@lru_cache(maxsize=1)
def fixed_anchor() -> FixedAnchor:
    """Extract and independently verify the pure part of block-26."""

    from plan6_fixtures import block26_u3_fixture
    from u3_moves import base_corner_stabilizer

    fixture = block26_u3_fixture()
    pairs = tuple(zip(fixture.indices, fixture.decomposition.terms))
    selected = tuple((index, term) for index, term in pairs
                     if spatial_class(compile_columns()[index]) == "pure")
    _require(len(selected) == 7
             and sum(spatial_class(compile_columns()[index]) == "margin"
                     for index in fixture.indices) == 19,
             "block-26 no longer splits as seven pure plus nineteen margin terms")
    indices = tuple(index for index, _ in selected)
    space = MatrixFormat(3, 3, 3).tensor_space(Z)
    decomposition = Decomposition(space, tuple(term for _, term in selected))
    expected = Tensor(space, {
        (
            MatrixFormat(3, 3, 3).flat_index(0, i, j),
            MatrixFormat(3, 3, 3).flat_index(1, j, k),
            MatrixFormat(3, 3, 3).flat_index(2, i, k),
        ): 1
        for i, j, k in product(range(2), repeat=3)
    })
    _require(decomposition.is_nonzero_presentation
             and decomposition.expand() == expected,
             "embedded Strassen terms do not equal the exact corner target")
    profile_inventory = Counter(compile_columns()[index].profile for index in indices)
    goal_inventory = Counter(compile_columns()[index].goal_bucket for index in indices)
    _require(profile_inventory == Counter({"122": 2, "212": 2, "221": 2, "222": 1})
             and goal_inventory == Counter({1: 6, 2: 1}),
             "embedded Strassen support inventory changed")
    corner_order = len(base_corner_stabilizer())
    support_order = len(word_stabilizer(indices))
    payload = {
        "indices": list(indices),
        "factors": [[list(factor) for factor in term.factors]
                    for term in decomposition.terms],
        "corner": [list(values) for values in BASE_CORNER],
    }
    return FixedAnchor(
        indices, decomposition, corner_order, support_order, stable_digest(payload)
    )


@lru_cache(maxsize=1)
def residual_goals() -> tuple[int, ...]:
    values = tuple(goal for goal in goal_cells() if goal not in set(base_corner_cells()))
    _require(len(values) == 19, "fixed corner does not leave nineteen goals")
    return values


@lru_cache(maxsize=1)
def _goal_coordinates() -> Mapping[int, tuple[int, int, int]]:
    return {
        goal: coordinate
        for goal, coordinate in zip(
            goal_cells(), product(range(3), repeat=3)
        )
    }


@dataclass(frozen=True, slots=True)
class ResidualEdge:
    ordinal: int
    endpoints: tuple[int, int]
    distance: int
    seed_indices: tuple[int, ...]
    low_seed_index: int | None

    @property
    def endpoint_mask(self) -> int:
        goals = residual_goals()
        ordinal = {goal: index for index, goal in enumerate(goals)}
        return (1 << ordinal[self.endpoints[0]]) | (1 << ordinal[self.endpoints[1]])

    def to_data(self) -> dict[str, object]:
        return {
            "ordinal": self.ordinal,
            "endpoints": list(self.endpoints),
            "coordinates": [list(_goal_coordinates()[goal]) for goal in self.endpoints],
            "distance": self.distance,
            "seed_indices": list(self.seed_indices),
            "low_seed_index": self.low_seed_index,
        }


@lru_cache(maxsize=1)
def residual_edges() -> tuple[ResidualEdge, ...]:
    """Compile all 171 residual goal pairs and their concrete seeds."""

    records = compile_columns()
    output = []
    for ordinal, (left, right) in enumerate(combinations(residual_goals(), 2)):
        distance = sum(a != b for a, b in zip(
            _goal_coordinates()[left], _goal_coordinates()[right]
        ))
        seeds = seed_pair_index()[(left, right)]
        low = tuple(index for index in seeds
                    if records[index].local_rectangle_codimension == 1)
        _require((distance == 1 and len(seeds) == 9 and len(low) == 1)
                 or (distance in (2, 3) and len(seeds) == 1 and not low),
                 "residual seed multiplicity/curvature model changed")
        output.append(ResidualEdge(
            ordinal, (left, right), distance, seeds, low[0] if low else None
        ))
    result = tuple(output)
    _require(Counter(edge.distance for edge in result) == Counter({1: 45, 2: 78, 3: 48})
             and sum(len(edge.seed_indices) for edge in result) == 531,
             "weighted residual K19 census changed")
    return result


@lru_cache(maxsize=1)
def low_edges() -> tuple[ResidualEdge, ...]:
    result = tuple(edge for edge in residual_edges() if edge.distance == 1)
    _require(len(result) == 45
             and Counter(compile_columns()[edge.low_seed_index].profile  # type: ignore[index]
                         for edge in result)
             == Counter({"122": 15, "212": 15, "221": 15}),
             "low residual edge profile census changed")
    return result


@lru_cache(maxsize=1)
def flexible_margin_domains() -> Mapping[int, tuple[int, ...]]:
    """Return the 25 external flexible cover-one choices at each residual goal."""

    by_goal: dict[int, list[int]] = {goal: [] for goal in residual_goals()}
    for record in compile_columns():
        if (record.goal_bucket == 1
                and record.goal_pins[0] in by_goal
                and record.profile in FLEXIBLE_PROFILES
                and spatial_class(record) == "margin"):
            by_goal[record.goal_pins[0]].append(record.index)
    result = {goal: tuple(indices) for goal, indices in by_goal.items()}
    records = compile_columns()
    for goal, indices in result.items():
        _require(len(indices) == 25, f"residual goal {goal} lost its 25 choices")
        inventory = Counter((records[index].profile, len(records[index].junk_cells))
                            for index in indices)
        _require(inventory == Counter({
            ("111", 0): 1,
            ("112", 1): 8,
            ("121", 1): 8,
            ("211", 1): 8,
        }), f"residual goal {goal} flexible profile/junk split changed")
        labels = tuple(records[index].junk_cells[0]
                       for index in indices if records[index].junk_cells)
        _require(len(labels) == len(set(labels)) == 24,
                 f"residual goal {goal} has duplicate flexible junk labels")
    return result


@dataclass(frozen=True, slots=True)
class AnchoredRoot:
    ordinal: int
    edge_ordinals: tuple[int, int, int]
    seed_indices: tuple[int, int, int]
    matched_goals: tuple[int, ...]
    unmatched_goals: tuple[int, ...]
    boundary_mask: int
    covered_mask: int
    uncovered_mask: int

    def __post_init__(self) -> None:
        _require(type(self.ordinal) is int and self.ordinal >= 0,
                 "root ordinal is malformed")
        _require(type(self.edge_ordinals) is tuple
                 and len(self.edge_ordinals) == 3
                 and self.edge_ordinals == tuple(sorted(set(self.edge_ordinals)))
                 and all(type(value) is int and 0 <= value < 171
                         for value in self.edge_ordinals),
                 "root edge key is malformed")
        _require(type(self.seed_indices) is tuple
                 and len(self.seed_indices) == 3
                 and len(set(self.seed_indices)) == 3
                 and all(type(value) is int and 0 <= value < 91_125
                         for value in self.seed_indices),
                 "root seed key is malformed")
        residual = set(residual_goals())
        _require(self.matched_goals == tuple(sorted(set(self.matched_goals)))
                 and self.unmatched_goals == tuple(sorted(set(self.unmatched_goals)))
                 and len(self.matched_goals) == 6
                 and len(self.unmatched_goals) == 13
                 and set(self.matched_goals).isdisjoint(self.unmatched_goals)
                 and set(self.matched_goals) | set(self.unmatched_goals) == residual,
                 "root matched/unmatched partition is malformed")
        _require(all(type(mask) is int and mask >= 0 for mask in (
            self.boundary_mask, self.covered_mask, self.uncovered_mask
        )) and self.uncovered_mask == self.boundary_mask & ~self.covered_mask,
                 "root boundary masks are inconsistent")

    @property
    def root_sha256(self) -> str:
        return stable_digest({
            "ordinal": self.ordinal,
            "edge_ordinals": list(self.edge_ordinals),
            "seed_indices": list(self.seed_indices),
            "matched_goals": list(self.matched_goals),
            "unmatched_goals": list(self.unmatched_goals),
            "boundary_hex": hex(self.boundary_mask),
            "covered_hex": hex(self.covered_mask),
            "uncovered_hex": hex(self.uncovered_mask),
        })

    def to_data(self) -> dict[str, object]:
        return {
            "ordinal": self.ordinal,
            "root_sha256": self.root_sha256,
            "edge_ordinals": list(self.edge_ordinals),
            "seed_indices": list(self.seed_indices),
            "matched_goals": list(self.matched_goals),
            "unmatched_goals": list(self.unmatched_goals),
            "boundary_cells": _mask_cells(self.boundary_mask),
            "covered_boundary_cells": _mask_cells(self.boundary_mask & self.covered_mask),
            "uncovered_boundary_cells": _mask_cells(self.uncovered_mask),
            "exact_solution_count": 0 if self.uncovered_mask else None,
        }


def _mask_cells(mask: int) -> list[int]:
    output = []
    value = mask
    while value:
        bit = value & -value
        output.append(bit.bit_length() - 1)
        value ^= bit
    return output


def _root_from_edges(ordinal: int, edges: tuple[ResidualEdge, ...]) -> AnchoredRoot:
    _require(len(edges) == 3 and len({goal for edge in edges
                                     for goal in edge.endpoints}) == 6,
             "anchored root edges are not a three-matching")
    records = compile_columns()
    seeds = tuple(edge.low_seed_index for edge in edges)
    _require(all(type(seed) is int for seed in seeds), "root omitted a low seed")
    seed_indices = seeds  # type: ignore[assignment]
    seed_boxes = [set(records[index].box_cells) for index in seed_indices]
    _require(all(spatial_class(records[index]) == "margin" for index in seed_indices)
             and all(seed_boxes[left].isdisjoint(seed_boxes[right])
                     for left in range(3) for right in range(left + 1, 3)),
             "root low seeds are not pairwise-disjoint margin boxes")
    matched = tuple(sorted(goal for edge in edges for goal in edge.endpoints))
    unmatched = tuple(goal for goal in residual_goals() if goal not in set(matched))
    boundary = 0
    for seed in seed_indices:
        boundary ^= _bits(records[seed].junk_cells)
    covered = 0
    domains = flexible_margin_domains()
    for goal in unmatched:
        for index in domains[goal]:
            covered |= _bits(records[index].junk_cells)
    uncovered = boundary & ~covered

    # Rebuild the reduction from full 729-bit masks.  The fixed anchor is the
    # corner target modulo two, and each remaining domain option contributes
    # its unmatched goal plus zero or one junk label.
    _, _, target, _ = raw_dictionary()
    anchor_mask = 0
    for index in fixed_anchor().indices:
        anchor_mask ^= records[index].expansion_mask
    seed_mask = 0
    for index in seed_indices:
        seed_mask ^= records[index].expansion_mask
    unmatched_mask = _bits(unmatched)
    _require(target ^ anchor_mask ^ seed_mask == unmatched_mask ^ boundary,
             "reduced root boundary differs from the full 729-bit residual")
    for goal in unmatched:
        for index in domains[goal]:
            _require(records[index].expansion_mask
                     == (1 << goal) ^ _bits(records[index].junk_cells),
                     "one-goal flexible option differs from goal plus junk")
    return AnchoredRoot(
        ordinal,
        tuple(edge.ordinal for edge in edges),  # type: ignore[arg-type]
        seed_indices,  # type: ignore[arg-type]
        matched,
        unmatched,
        boundary,
        covered,
        uncovered,
    )


@lru_cache(maxsize=1)
def anchored_roots() -> tuple[AnchoredRoot, ...]:
    """Enumerate all raw low-seed three-matchings without symmetry quotient."""

    root_edges = tuple(
        edges for edges in combinations(low_edges(), 3)
        if len({goal for edge in edges for goal in edge.endpoints}) == 6
    )
    _require(len(root_edges) == 7_633, "raw J.0 root count changed")
    return tuple(_root_from_edges(ordinal, edges)
                 for ordinal, edges in enumerate(root_edges))


def verify_anchored_root(root: AnchoredRoot) -> AnchoredRoot:
    """Rebuild one root from its canonical edge key before downstream use."""

    _require(type(root) is AnchoredRoot, "root verifier requires an anchored root")
    edges = residual_edges()
    rebuilt = _root_from_edges(
        root.ordinal, tuple(edges[ordinal] for ordinal in root.edge_ordinals)
    )
    _require(rebuilt == root, "anchored root differs from its literal edge rebuild")
    return root


@lru_cache(maxsize=1)
def independent_root_edge_keys() -> tuple[tuple[int, int, int], ...]:
    """Enumerate the same matchings via six vertices and perfect pairings."""

    goals = residual_goals()
    by_pair = {edge.endpoints: edge.ordinal for edge in low_edges()}
    output: set[tuple[int, int, int]] = set()

    def pairings(vertices: tuple[int, ...]):
        if not vertices:
            yield ()
            return
        first = vertices[0]
        for position in range(1, len(vertices)):
            second = vertices[position]
            rest = vertices[1:position] + vertices[position + 1:]
            for suffix in pairings(rest):
                yield ((min(first, second), max(first, second)),) + suffix

    for chosen in combinations(goals, 6):
        for matching in pairings(chosen):
            try:
                ordinals = tuple(sorted(by_pair[pair] for pair in matching))
            except KeyError:
                continue
            output.add(ordinals)  # type: ignore[arg-type]
    result = tuple(sorted(output))
    _require(len(result) == 7_633, "independent six-vertex root count changed")
    return result


@lru_cache(maxsize=1)
def independent_boundary_census() -> dict[str, object]:
    """Recompile all boundaries from the independent matching enumeration.

    This path never consumes an ``AnchoredRoot`` mask.  It starts from the
    independently enumerated edge triples and rebuilds literal seed junk and
    unmatched-domain reachability from dictionary columns.
    """

    records = compile_columns()
    edges = residual_edges()
    domains = flexible_margin_domains()
    boundary_histogram = Counter()
    covered_histogram = Counter()
    uncovered_histogram = Counter()
    rows = []
    for ordinals in independent_root_edge_keys():
        selected = tuple(edges[ordinal] for ordinal in ordinals)
        matched = {goal for edge in selected for goal in edge.endpoints}
        unmatched = tuple(goal for goal in residual_goals() if goal not in matched)
        boundary = 0
        for edge in selected:
            _require(edge.low_seed_index is not None,
                     "independent root selected a non-low edge")
            boundary ^= _bits(records[edge.low_seed_index].junk_cells)
        covered = 0
        for goal in unmatched:
            for index in domains[goal]:
                covered |= _bits(records[index].junk_cells)
        uncovered = boundary & ~covered
        boundary_histogram[boundary.bit_count()] += 1
        covered_histogram[(boundary & covered).bit_count()] += 1
        uncovered_histogram[uncovered.bit_count()] += 1
        rows.append((ordinals, hex(boundary), hex(boundary & covered), hex(uncovered)))
    _require(boundary_histogram == Counter({6: 7_633})
             and covered_histogram == Counter({0: 7_633})
             and uncovered_histogram == Counter({6: 7_633}),
             "independent literal boundary census changed")
    return {
        "kind": "plan8_independent_boundary_census",
        "root_count": len(rows),
        "boundary_size_histogram": dict(sorted(boundary_histogram.items())),
        "covered_boundary_size_histogram": dict(sorted(covered_histogram.items())),
        "uncovered_boundary_size_histogram": dict(sorted(uncovered_histogram.items())),
        "literal_boundary_sha256": stable_digest(rows),
    }


@lru_cache(maxsize=1)
def seed_boundary_incidence_report() -> dict[str, object]:
    """Prove that every low-seed port is visible only from its endpoints."""

    records = compile_columns()
    domains = flexible_margin_domains()
    incidences = []
    profile_pairs = Counter()
    for edge in low_edges():
        seed = records[edge.low_seed_index]  # type: ignore[index]
        _require(len(seed.junk_cells) == 2, "low seed lost its two-cell boundary")
        for junk in seed.junk_cells:
            touching = tuple(sorted(
                (goal, index, records[index].profile)
                for goal, indices in domains.items()
                for index in indices if junk in records[index].junk_cells
            ))
            _require(len(touching) == 2
                     and {goal for goal, _, _ in touching} == set(edge.endpoints),
                     "a low-seed boundary cell is visible from a foreign goal")
            profiles = tuple(sorted(profile for _, _, profile in touching))
            expected = {
                "122": ("112", "121"),
                "212": ("112", "211"),
                "221": ("121", "211"),
            }[seed.profile]
            _require(profiles == expected,
                     "low-seed/flexible port profile identity changed")
            profile_pairs[(seed.profile, profiles)] += 1
            incidences.append({
                "edge": edge.ordinal,
                "seed": seed.index,
                "seed_profile": seed.profile,
                "junk_cell": junk,
                "touching": [
                    {"goal": goal, "column": index, "profile": profile}
                    for goal, index, profile in touching
                ],
            })
    _require(len(incidences) == 90
             and sorted(profile_pairs.values()) == [30, 30, 30],
             "low-seed port incidence census changed")
    return {
        "kind": "plan8_low_seed_boundary_incidence",
        "low_seed_count": 45,
        "seed_junk_incidence_count": 90,
        "foreign_goal_incidence_count": 0,
        "profile_pair_counts": {
            f"{seed}:{','.join(profiles)}": count
            for (seed, profiles), count in sorted(profile_pairs.items())
        },
        "incidences": incidences,
        "incidence_sha256": stable_digest(incidences),
    }


@lru_cache(maxsize=1)
def nonlinear_margin_escape_report() -> dict[str, object]:
    """Measure the smallest literal widening that can touch low-seed ports.

    The edge-local table identifies the profile mechanism.  The root-local
    table then imposes all six matched goals of each actual root and proves
    that its thirteen unmatched domains can still reach every boundary port.
    """

    records = compile_columns()
    residual = set(residual_goals())
    one_goal_by_junk: dict[int, list[ColumnRecord]] = defaultdict(list)
    for record in records:
        if record.goal_bucket == 1:
            for junk in record.junk_cells:
                one_goal_by_junk[junk].append(record)
    nonlinear_margin_profiles = Counter()
    low_seed_profiles = Counter()
    flexible_junction_foreign = 0
    distinct_columns: set[int] = set()
    for edge in low_edges():
        seed = records[edge.low_seed_index]  # type: ignore[index]
        allowed_goals = residual - set(edge.endpoints)
        for junk in seed.junk_cells:
            for record in one_goal_by_junk[junk]:
                if record.goal_pins[0] not in allowed_goals:
                    continue
                kind = spatial_class(record)
                if kind == "margin" and record.profile not in FLEXIBLE_PROFILES:
                    nonlinear_margin_profiles[record.profile] += 1
                    low_seed_profiles[seed.profile] += 1
                    distinct_columns.add(record.index)
                if kind == "junction" and record.profile in FLEXIBLE_PROFILES:
                    flexible_junction_foreign += 1
    _require(nonlinear_margin_profiles == Counter({
        "122": 118, "212": 118, "221": 118, "222": 3_480,
    }) and low_seed_profiles == Counter({
        "122": 1_278, "212": 1_278, "221": 1_278,
    }) and flexible_junction_foreign == 0,
             "minimal low-seed boundary-escape census changed")

    nonlinear_by_goal: dict[int, list[int]] = {
        goal: [] for goal in residual_goals()
    }
    for record in records:
        if (record.goal_bucket == 1
                and record.goal_pins[0] in nonlinear_by_goal
                and spatial_class(record) == "margin"
                and record.profile not in FLEXIBLE_PROFILES):
            nonlinear_by_goal[record.goal_pins[0]].append(
                _bits(record.junk_cells)
            )
    root_reach_histogram = Counter()
    root_port_incidence_histogram = Counter()
    for root in anchored_roots():
        reached = 0
        incidences = 0
        for goal in root.unmatched_goals:
            for junk_mask in nonlinear_by_goal[goal]:
                overlap = root.boundary_mask & junk_mask
                reached |= overlap
                incidences += overlap.bit_count()
        root_reach_histogram[reached.bit_count()] += 1
        root_port_incidence_histogram[incidences] += 1
    _require(root_reach_histogram == Counter({6: 7_633})
             and min(root_port_incidence_histogram) == 142
             and max(root_port_incidence_histogram) == 270,
             "root-local nonlinear-margin escape census changed")
    return {
        "kind": "plan8_nonlinear_margin_escape",
        "nonlinear_margin_port_incidence_count": sum(
            nonlinear_margin_profiles.values()
        ),
        "nonlinear_margin_profile_counts": dict(sorted(
            nonlinear_margin_profiles.items()
        )),
        "incidences_by_low_seed_profile": dict(sorted(low_seed_profiles.items())),
        "distinct_nonlinear_margin_columns": len(distinct_columns),
        "foreign_flexible_junction_port_incidences": flexible_junction_foreign,
        "root_local": {
            "root_count": 7_633,
            "reachable_boundary_size_histogram": {
                str(size): count
                for size, count in sorted(root_reach_histogram.items())
            },
            "port_incidence_minimum": min(root_port_incidence_histogram),
            "port_incidence_maximum": max(root_port_incidence_histogram),
            "port_incidence_histogram": {
                str(count): roots
                for count, roots in sorted(root_port_incidence_histogram.items())
            },
            "domain_rule": (
                "adjoin nonlinear margin cover-one choices only at each root's "
                "thirteen unmatched goals"
            ),
        },
        "recommended_next_lane": (
            "retain the fixed anchor, low-seed roots, and flexible choices; "
            "adjoin nonlinear margin cover-one columns before junctions"
        ),
        "automatic_flexible_lift_survives": False,
    }


@lru_cache(maxsize=1)
def root_census() -> dict[str, object]:
    """Return the complete exact J.0 exclusion and coverage manifest."""

    roots = anchored_roots()
    producer_keys = tuple(root.edge_ordinals for root in roots)
    independent = independent_root_edge_keys()
    _require(tuple(sorted(producer_keys)) == independent,
             "the two raw-root enumerators disagree")
    boundary_histogram = Counter(root.boundary_mask.bit_count() for root in roots)
    covered_histogram = Counter(
        (root.boundary_mask & root.covered_mask).bit_count() for root in roots
    )
    uncovered_histogram = Counter(root.uncovered_mask.bit_count() for root in roots)
    _require(boundary_histogram == Counter({6: 7_633})
             and covered_histogram == Counter({0: 7_633})
             and uncovered_histogram == Counter({6: 7_633}),
             "universal J.0 uncovered-boundary identity changed")
    seed_boundary_incidence_report()
    independent_boundaries = independent_boundary_census()
    _require(independent_boundaries["root_count"] == len(roots)
             and independent_boundaries["boundary_size_histogram"] == {6: 7_633}
             and independent_boundaries["covered_boundary_size_histogram"]
             == {0: 7_633}
             and independent_boundaries["uncovered_boundary_size_histogram"]
             == {6: 7_633},
             "producer and independent boundary censuses disagree")
    manifest = [list(key) for key in producer_keys]
    return {
        "kind": "plan8_anchored_root_census",
        "raw_root_count": len(roots),
        "independent_root_count": len(independent),
        "root_enumerators_agree": True,
        "independent_literal_boundary_sha256": independent_boundaries[
            "literal_boundary_sha256"
        ],
        "boundary_size_histogram": {str(k): v for k, v in boundary_histogram.items()},
        "covered_boundary_size_histogram": {
            str(k): v for k, v in covered_histogram.items()
        },
        "uncovered_boundary_size_histogram": {
            str(k): v for k, v in uncovered_histogram.items()
        },
        "exact_zero_solution_roots": 7_633,
        "root_manifest_sha256": stable_digest(manifest),
        "claim_scope": (
            "fixed exact base-corner Strassen anchor; three disjoint distance-one "
            "low seeds; thirteen flexible margin one-goal terms"
        ),
        "reason": (
            "each of six odd seed-boundary cells is visible only from its two "
            "already-matched endpoint goals"
        ),
        "tensor_rank_lower_bound_claimed": False,
    }


__all__ = [
    "AnchoredRoot", "BASE_CORNER", "EXPECTED_SPATIAL", "FixedAnchor",
    "ResidualEdge", "U3AnchorError", "anchored_roots", "base_corner_cells",
    "corner_split_report", "fixed_anchor", "flexible_margin_domains",
    "independent_boundary_census", "independent_root_edge_keys", "low_edges",
    "residual_edges",
    "nonlinear_margin_escape_report", "residual_goals", "root_census",
    "seed_boundary_incidence_report", "spatial_class", "verify_anchored_root",
]
