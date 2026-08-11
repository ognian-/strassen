"""Corner-relative deficit components for the Plan-9 discovery atlas.

The atlas has three deliberately different levels.

``projected``
    A six-port nonlinear core, possibly with an unclosed off-port residual.
``support``
    A literal GF(2) word whose residual presentation equals the nineteen
    singleton terms of block-26.
``algorithmic``
    A support word with supplied rational factors whose signed relative
    components each expand to zero over ``Q``.

Only the latter two levels have relative deficit components.  In particular,
port feasibility is never silently promoted to a molecule or a move.
"""

from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import dataclass
from fractions import Fraction
from functools import lru_cache
from typing import Mapping, Sequence

from exact_linalg import Q
from plan6_fixtures import block26_u3_fixture
from tensor_scheme import MatrixFormat, RankOneTerm
from u3_anchor import AnchoredRoot, anchored_roots, fixed_anchor
from u3_branch import stable_digest
from u3_compiler import compile_columns
from u3_j1m6 import (
    J1M6Core,
    J1M6Problem,
    J1M6SupportWitness,
    replay_support_witness,
    solve_core,
)
from u3_symmetry import U3Symmetry, apply_word, word_stabilizer


ATLAS_LEVELS = frozenset(("projected", "support", "algorithmic"))
SUPPORT_COEFFICIENT_STATUSES = frozenset((
    "not_attempted",
    "all_one_unknown",
    "finite_sign_unknown",
    "rational_probe_unknown",
    "affine_negative",
))


class DeficitAtlasError(ValueError):
    """A projected template or relative component is malformed."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise DeficitAtlasError(message)


def validated_support_coefficient_status(
    *, algorithmic: bool, status: str
) -> str:
    """Keep a support-only status from claiming an unprovided rational lift."""

    _require(type(algorithmic) is bool,
             "algorithmic coefficient-status flag is malformed")
    if algorithmic:
        return "verified_rational_729"
    _require(status in SUPPORT_COEFFICIENT_STATUSES,
             "support atlas coefficient status overclaims its unlifted word")
    return status


def _mask_cells(mask: int) -> tuple[int, ...]:
    output = []
    value = mask
    while value:
        bit = value & -value
        output.append(bit.bit_length() - 1)
        value ^= bit
    return tuple(output)


def _xor(masks: Sequence[int]) -> int:
    output = 0
    for mask in masks:
        output ^= mask
    return output


def _tensor_cell(coordinate: Sequence[int]) -> int:
    _require(len(coordinate) == 3, "tensor coordinate is not ternary")
    return (coordinate[0] * 9 + coordinate[1]) * 9 + coordinate[2]


def _expanded_term(term: RankOneTerm) -> dict[int, Fraction]:
    _require(type(term) is RankOneTerm, "relative factor map is not rank one")
    return {
        _tensor_cell(coordinate): Fraction(value)
        for coordinate, value in term.iter_expanded_entries()
    }


def _term_support(term: RankOneTerm) -> tuple[int, int, int]:
    output = []
    for factor in term.factors:
        mask = 0
        for position, value in enumerate(factor):
            if value != 0:
                mask |= 1 << position
        output.append(mask)
    return tuple(output)  # type: ignore[return-value]


def reference_residual_terms() -> Mapping[int, RankOneTerm]:
    """Return block-26's nineteen literal exterior singleton terms."""

    fixture = block26_u3_fixture()
    anchor = set(fixed_anchor().indices)
    output = {
        index: term.base_change(Q)
        for index, term in zip(fixture.indices, fixture.decomposition.terms)
        if index not in anchor
    }
    _require(len(output) == 19, "block-26 lost its nineteen residual terms")
    records = compile_columns()
    _require(all(records[index].profile == "111"
                 and len(records[index].box_cells) == 1
                 for index in output),
             "block-26 residual reference is not singleton-pure")
    return output


@dataclass(frozen=True, order=True, slots=True)
class RelativeNode:
    """One uncancelled term on the reference or candidate side."""

    side: str
    column: int
    role: str

    def __post_init__(self) -> None:
        _require(self.side in ("reference", "candidate"),
                 "relative node has an unknown side")
        _require(type(self.column) is int and 0 <= self.column < 91_125,
                 "relative node column is malformed")
        allowed = ("reference_singleton", "seed", "nonlinear", "flexible")
        _require(self.role in allowed, "relative node has an unknown role")
        _require((self.side == "reference") ==
                 (self.role == "reference_singleton"),
                 "relative node side and role disagree")


@dataclass(frozen=True, slots=True)
class RelativeComponent:
    """One physical-cell component of a signed relative presentation."""

    nodes: tuple[RelativeNode, ...]
    cells: tuple[int, ...]
    reference_count: int
    candidate_count: int
    deficit: int
    seed_count: int
    nonlinear_count: int
    flexible_count: int
    support_zero: bool
    rational_zero: bool | None

    def __post_init__(self) -> None:
        _require(self.nodes == tuple(sorted(set(self.nodes))) and self.nodes,
                 "relative component nodes are not canonical")
        _require(self.cells == tuple(sorted(set(self.cells))) and self.cells,
                 "relative component cells are not canonical")
        inventory = Counter(node.role for node in self.nodes)
        _require(self.reference_count == inventory["reference_singleton"]
                 and self.seed_count == inventory["seed"]
                 and self.nonlinear_count == inventory["nonlinear"]
                 and self.flexible_count == inventory["flexible"]
                 and self.candidate_count == (
                     self.seed_count + self.nonlinear_count + self.flexible_count
                 )
                 and self.deficit == self.reference_count - self.candidate_count,
                 "relative component inventory does not conserve its deficit")
        _require(type(self.support_zero) is bool
                 and self.rational_zero in (None, True, False),
                 "relative component validation status is malformed")

    def to_data(self) -> dict[str, object]:
        records = compile_columns()
        return {
            "nodes": [{
                "side": node.side,
                "column": node.column,
                "role": node.role,
                "goal_pins": list(records[node.column].goal_pins),
            } for node in self.nodes],
            "cells": list(self.cells),
            "reference_count": self.reference_count,
            "candidate_count": self.candidate_count,
            "deficit": self.deficit,
            "seed_count": self.seed_count,
            "nonlinear_count": self.nonlinear_count,
            "flexible_count": self.flexible_count,
            "support_zero": self.support_zero,
            "rational_zero": self.rational_zero,
        }


def _candidate_roles(
    root: AnchoredRoot,
    nonlinear_columns: Sequence[int],
    flexible_columns: Sequence[int],
) -> dict[int, str]:
    nonlinear = tuple(nonlinear_columns)
    flexible = tuple(flexible_columns)
    _require(len(nonlinear) == 6 and len(set(nonlinear)) == 6,
             "relative candidate needs six nonlinear columns")
    _require(len(flexible) == 7 and len(set(flexible)) == 7,
             "relative candidate needs seven flexible columns")
    all_columns = root.seed_indices + nonlinear + flexible
    _require(len(all_columns) == len(set(all_columns)) == 16,
             "relative candidate residual repeats a term")
    roles = {column: "seed" for column in root.seed_indices}
    roles.update({column: "nonlinear" for column in nonlinear})
    roles.update({column: "flexible" for column in flexible})
    records = compile_columns()
    _require(all(records[column].profile in ("122", "212", "221", "222")
                 for column in root.seed_indices + nonlinear)
             and all(records[column].profile in ("111", "112", "121", "211")
                     for column in flexible),
             "relative candidate role changes a compiled profile")
    return roles


def _relative_nodes(
    roles: Mapping[int, str],
    *,
    candidate_terms: Mapping[int, RankOneTerm] | None,
    cancel_common: bool = True,
) -> tuple[RelativeNode, ...]:
    reference = reference_residual_terms()
    common = set(reference) & set(roles)
    cancelled = set()
    if not cancel_common:
        cancelled = set()
    elif candidate_terms is None:
        # At support level the same column is literally the same GF(2) box.
        cancelled = common
    else:
        for column in common:
            if _expanded_term(candidate_terms[column]) == _expanded_term(
                reference[column]
            ):
                cancelled.add(column)
    nodes = [
        RelativeNode("reference", column, "reference_singleton")
        for column in reference if column not in cancelled
    ]
    nodes.extend(
        RelativeNode("candidate", column, role)
        for column, role in roles.items() if column not in cancelled
    )
    return tuple(sorted(nodes))


def _components(nodes: tuple[RelativeNode, ...]) -> tuple[tuple[int, ...], ...]:
    records = compile_columns()
    parent = list(range(len(nodes)))

    def find(value: int) -> int:
        while parent[value] != value:
            parent[value] = parent[parent[value]]
            value = parent[value]
        return value

    def union(left: int, right: int) -> None:
        left_root, right_root = find(left), find(right)
        if left_root != right_root:
            parent[max(left_root, right_root)] = min(left_root, right_root)

    by_cell: dict[int, list[int]] = defaultdict(list)
    for ordinal, node in enumerate(nodes):
        for cell in records[node.column].box_cells:
            by_cell[cell].append(ordinal)
    for ordinals in by_cell.values():
        for ordinal in ordinals[1:]:
            union(ordinals[0], ordinal)
    grouped: dict[int, list[int]] = defaultdict(list)
    for ordinal in range(len(nodes)):
        grouped[find(ordinal)].append(ordinal)
    return tuple(sorted(tuple(values) for values in grouped.values()))


def _rational_component_zero(
    component_nodes: Sequence[RelativeNode],
    candidate_terms: Mapping[int, RankOneTerm],
) -> bool:
    reference = reference_residual_terms()
    total: dict[int, Fraction] = defaultdict(Fraction)
    for node in component_nodes:
        term = (reference[node.column] if node.side == "reference"
                else candidate_terms[node.column])
        sign = 1 if node.side == "reference" else -1
        for cell, value in _expanded_term(term).items():
            total[cell] += sign * value
    return all(value == 0 for value in total.values())


def decompose_relative_presentations(
    candidate_roles: Mapping[int, str],
    *,
    candidate_terms: Mapping[int, RankOneTerm] | None = None,
    cancel_common: bool = True,
) -> tuple[RelativeComponent, ...]:
    """Decompose one residual presentation against block-26.

    This lower-level routine performs literal support and optional rational
    checks but imposes no Plan-9 deficit law.  It exists both as an independent
    checker and as a small control surface: block-26 compared with itself,
    with common terms retained, gives nineteen one-cell zero components.
    """

    roles = dict(candidate_roles)
    _require(roles and all(type(column) is int and 0 <= column < 91_125
                           and role in ("seed", "nonlinear", "flexible")
                           for column, role in roles.items()),
             "generic relative candidate roles are malformed")
    if candidate_terms is not None:
        supplied = dict(candidate_terms)
        space = MatrixFormat(3, 3, 3).tensor_space(Q)
        _require(set(supplied) == set(roles)
                 and all(type(term) is RankOneTerm and term.space == space
                         for term in supplied.values()),
                 "generic rational relative comparison needs every candidate term")
        records = compile_columns()
        _require(all(_term_support(term) == records[column].factor_support_masks
                     for column, term in supplied.items()),
                 "generic rational relative factor changes a dictionary support")
        candidate_terms = supplied
    nodes = _relative_nodes(
        roles, candidate_terms=candidate_terms, cancel_common=cancel_common
    )
    if not nodes:
        return ()
    records = compile_columns()
    output = []
    for ordinals in _components(nodes):
        component_nodes = tuple(nodes[ordinal] for ordinal in ordinals)
        masks = [records[node.column].expansion_mask for node in component_nodes]
        cells = tuple(sorted({cell for node in component_nodes
                              for cell in records[node.column].box_cells}))
        inventory = Counter(node.role for node in component_nodes)
        reference_count = inventory["reference_singleton"]
        seed_count = inventory["seed"]
        nonlinear_count = inventory["nonlinear"]
        flexible_count = inventory["flexible"]
        output.append(RelativeComponent(
            component_nodes,
            cells,
            reference_count,
            seed_count + nonlinear_count + flexible_count,
            reference_count - seed_count - nonlinear_count - flexible_count,
            seed_count,
            nonlinear_count,
            flexible_count,
            _xor(masks) == 0,
            (None if candidate_terms is None else
             _rational_component_zero(component_nodes, candidate_terms)),
        ))
    return tuple(sorted(output, key=lambda component: component.nodes))


def relative_components(
    problem: J1M6Problem,
    witness: J1M6SupportWitness,
    *,
    candidate_terms: Mapping[int, RankOneTerm] | None = None,
) -> tuple[RelativeComponent, ...]:
    """Build the signed split of one literally replayed J.1m6 support word."""

    _require(type(problem) is J1M6Problem
             and type(witness) is J1M6SupportWitness,
             "relative atlas requires a typed J.1m6 problem and witness")
    replay_support_witness(problem, witness)
    root = anchored_roots()[problem.root_ordinal]
    _require(root.root_sha256 == problem.root_sha256,
             "relative atlas root and problem disagree")
    flexible_columns = tuple(column for _, column in witness.flexible_choices)
    roles = _candidate_roles(root, witness.core.columns, flexible_columns)
    if candidate_terms is not None:
        supplied = dict(candidate_terms)
        space = MatrixFormat(3, 3, 3).tensor_space(Q)
        _require(set(supplied) == set(roles)
                 and all(type(term) is RankOneTerm and term.space == space
                         for term in supplied.values()),
                 "algorithmic atlas needs every residual candidate factor")
        records = compile_columns()
        _require(all(_term_support(term) == records[column].factor_support_masks
                     for column, term in supplied.items()),
                 "algorithmic atlas factor changes a dictionary support")
        candidate_terms = supplied

    result = decompose_relative_presentations(
        roles, candidate_terms=candidate_terms, cancel_common=True
    )
    _require(result and all(component.support_zero for component in result),
             "relative candidate is not a literal GF(2) support equality")
    _require(sum(component.deficit for component in result) == 3,
             "relative component deficits do not sum to three")
    for component in result:
        if component.seed_count:
            _require(component.nonlinear_count == 2 * component.seed_count
                     and component.deficit == component.seed_count,
                     "positive component violates the J.1m6 port/deficit law")
        else:
            _require(component.deficit == 0,
                     "seed-free relative component is not a zero-deficit buffer")
    partition = tuple(sorted(component.deficit for component in result
                             if component.deficit > 0))
    _require(partition in ((1, 1, 1), (1, 2), (3,)),
             "relative support has an impossible deficit-three partition")
    if candidate_terms is not None:
        _require(all(component.rational_zero for component in result),
                 "an alleged algorithmic component does not vanish over Q")
    return result


def _interaction_count(columns: Sequence[int]) -> int:
    counts = Counter(cell for column in columns
                     for cell in compile_columns()[column].box_cells)
    return sum(max(0, count - 1) for count in counts.values())


def _greedy_core_width(columns: Sequence[int]) -> int:
    """A deterministic min-fill upper bound on physical-overlap treewidth."""

    columns = tuple(columns)
    records = compile_columns()
    cells = {column: set(records[column].junk_cells) for column in columns}
    adjacency = {
        column: {other for other in columns if other != column
                 and cells[column] & cells[other]}
        for column in columns
    }
    width = 0
    while adjacency:
        def score(vertex: int) -> tuple[int, int, int]:
            neighbours = adjacency[vertex]
            missing = sum(right not in adjacency[left]
                          for position, left in enumerate(sorted(neighbours))
                          for right in sorted(neighbours)[position + 1:])
            return missing, len(neighbours), vertex
        vertex = min(adjacency, key=score)
        neighbours = tuple(adjacency[vertex])
        width = max(width, len(neighbours))
        for position, left in enumerate(neighbours):
            for right in neighbours[position + 1:]:
                adjacency[left].add(right)
                adjacency[right].add(left)
        for neighbour in neighbours:
            adjacency[neighbour].discard(vertex)
        del adjacency[vertex]
    return width


@lru_cache(maxsize=1)
def _exact_anchor_stabilizer() -> tuple[U3Symmetry, ...]:
    """The subgroup preserving the seven signed anchor terms, not just boxes."""

    anchor = fixed_anchor()
    target = tuple(sorted(
        tuple(sorted(_expanded_term(term.base_change(Q)).items()))
        for term in anchor.decomposition.terms
    ))
    output = []
    for element in word_stabilizer(anchor.indices):
        permutation = element.cell_permutation()
        image = tuple(sorted(
            tuple(sorted((permutation[cell], value)
                         for cell, value in _expanded_term(
                             term.base_change(Q)
                         ).items()))
            for term in anchor.decomposition.terms
        ))
        if image == target:
            output.append(element)
    result = tuple(output)
    _require(len(result) == 6,
             "exact signed-anchor point stabilizer changed from order six")
    return result


def exact_anchor_stabilizer() -> tuple[U3Symmetry, ...]:
    """Return the exact six-element stabilizer of the signed anchor point."""

    return _exact_anchor_stabilizer()


def _anchor_orbit_data(word: Sequence[int], *, algorithmic: bool) -> dict[str, object]:
    support_group = word_stabilizer(fixed_anchor().indices)
    group = _exact_anchor_stabilizer() if algorithmic else support_group
    images = tuple(sorted({apply_word(element, word) for element in group}))
    _require(len(support_group) == 12 and images,
             "fixed-anchor stabilizer calibration changed")
    data = {
        "stabilizer_kind": (
            "exact_signed_anchor_point" if algorithmic else "anchor_support"
        ),
        "anchor_support_stabilizer_order": len(support_group),
        "active_stabilizer_order": len(group),
        "orbit_size": len(images),
        "canonical_word": list(images[0]),
        "canonical_word_sha256": stable_digest(list(images[0])),
    }
    if algorithmic:
        data["coefficient_point_canonicalization"] = (
            "not_performed; only the support word is canonicalized under the "
            "exact signed-anchor stabilizer"
        )
    return data


def _core_component_data(core: J1M6Core) -> list[dict[str, object]]:
    """Describe physical-overlap components of the six nonlinear repairs."""

    records = compile_columns()
    remaining = set(range(6))
    output = []
    while remaining:
        start = min(remaining)
        component = {start}
        frontier = [start]
        remaining.remove(start)
        while frontier:
            current = frontier.pop()
            cells = set(records[core.choices[current].column].junk_cells)
            neighbours = tuple(other for other in remaining
                               if cells & set(records[core.choices[other].column]
                                              .junk_cells))
            for other in neighbours:
                remaining.remove(other)
                component.add(other)
                frontier.append(other)
        choices = tuple(core.choices[index] for index in sorted(component))
        masks = tuple(choice.off_port_mask for choice in choices)
        columns = tuple(choice.column for choice in choices)
        counts = Counter(cell for column in columns
                         for cell in records[column].junk_cells)
        output.append({
            "columns": list(columns),
            "goals": [choice.goal for choice in choices],
            "ports": [choice.port_cell for choice in choices],
            "profiles": [choice.profile for choice in choices],
            "off_port_residual_cells": list(_mask_cells(_xor(masks))),
            "interaction_count": sum(max(0, count - 1)
                                     for count in counts.values()),
        })
    return sorted(output, key=lambda item: item["columns"])


def projected_template(problem: J1M6Problem, core: J1M6Core) -> dict[str, object]:
    """Describe a port-feasible core without claiming full support closure."""

    _require(core.problem_sha256 == problem.problem_sha256,
             "projected core belongs to another problem")
    root = anchored_roots()[problem.root_ordinal]
    ports = [[choice.port_cell, choice.goal, choice.column]
             for choice in core.choices]
    record = {
        "kind": "plan9_deficit_template",
        "level": "projected",
        "root_ordinal": problem.root_ordinal,
        "root_edges": list(root.edge_ordinals),
        "seed_indices": list(root.seed_indices),
        "core_ordinal": core.ordinal,
        "nonlinear_columns": list(core.columns),
        "profiles": [choice.profile for choice in core.choices],
        "port_signature": ports,
        "off_port_residual_cells": list(_mask_cells(core.rho_mask)),
        "residual_weight": core.rho_mask.bit_count(),
        "h": 6,
        "nu_222": core.nu_222,
        "core_curvature": 6 + 3 * core.nu_222,
        "residual_curvature_with_seeds": 9 + 3 * core.nu_222,
        "core_width_upper_bound": _greedy_core_width(core.columns),
        "core_interaction_count": _interaction_count(core.columns),
        "core_components": _core_component_data(core),
        "support_count": None,
        "coefficient_status": "not_applicable_projected",
        "relative_components": [],
        "deficit_partition": None,
        "claim_scope": "six-port projection only; not a support word or move",
    }
    record["template_sha256"] = stable_digest(record)
    return record


def support_template(
    problem: J1M6Problem,
    witness: J1M6SupportWitness,
    *,
    candidate_terms: Mapping[int, RankOneTerm] | None = None,
    coefficient_status: str = "not_attempted",
) -> dict[str, object]:
    """Build a support or algorithmic template after literal validation."""

    replay_support_witness(problem, witness)
    solved = solve_core(problem, witness.core)
    _require(solved.witness is not None and solved.flexible is not None
             and solved.flexible.solution_count > 0,
             "support atlas core did not replay to an exact positive count")
    support_count = solved.flexible.solution_count
    checked_status = validated_support_coefficient_status(
        algorithmic=candidate_terms is not None,
        status=coefficient_status,
    )
    root = anchored_roots()[problem.root_ordinal]
    flexible = tuple(column for _, column in witness.flexible_choices)
    components = relative_components(
        problem, witness, candidate_terms=candidate_terms
    )
    residual = root.seed_indices + witness.core.columns + flexible
    full_word = tuple(sorted(fixed_anchor().indices + residual))
    level = "algorithmic" if candidate_terms is not None else "support"
    partition = tuple(sorted(component.deficit for component in components
                             if component.deficit > 0))
    record = {
        "kind": "plan9_deficit_template",
        "level": level,
        "root_ordinal": problem.root_ordinal,
        "root_edges": list(root.edge_ordinals),
        "seed_indices": list(root.seed_indices),
        "core_ordinal": witness.core.ordinal,
        "nonlinear_columns": list(witness.core.columns),
        "flexible_columns": list(flexible),
        "profiles": [choice.profile for choice in witness.core.choices],
        "port_signature": [[choice.port_cell, choice.goal, choice.column]
                           for choice in witness.core.choices],
        "off_port_residual_cells": list(_mask_cells(witness.core.rho_mask)),
        "h": 6,
        "nu_222": witness.core.nu_222,
        "core_curvature": 6 + 3 * witness.core.nu_222,
        "residual_curvature_with_seeds": 9 + 3 * witness.core.nu_222,
        "full_word_interaction_count": _interaction_count(full_word),
        "core_width_upper_bound": _greedy_core_width(witness.core.columns),
        "core_interaction_count": _interaction_count(witness.core.columns),
        "core_components": _core_component_data(witness.core),
        "support_count": support_count,
        "coefficient_status": checked_status,
        "support_word": list(full_word),
        "support_word_sha256": stable_digest(list(full_word)),
        "relative_components": [component.to_data() for component in components],
        "deficit_partition": list(partition),
        "zero_deficit_buffer_count": sum(component.deficit == 0
                                         for component in components),
        "anchor_orbit": _anchor_orbit_data(
            full_word, algorithmic=candidate_terms is not None
        ),
        "claim_scope": (
            "exact rational relative equality" if level == "algorithmic"
            else "literal GF(2) support equality; coefficient fiber unclassified"
        ),
    }
    record["template_sha256"] = stable_digest(record)
    return record


__all__ = [
    "ATLAS_LEVELS", "SUPPORT_COEFFICIENT_STATUSES", "DeficitAtlasError",
    "RelativeComponent", "RelativeNode",
    "decompose_relative_presentations", "exact_anchor_stabilizer",
    "projected_template",
    "reference_residual_terms", "relative_components", "support_template",
    "validated_support_coefficient_status",
]
