"""Reusable signed-incidence algebra for clean cap-bounded tensor words.

The module is dimension independent and import safe.  It separates the two
linear maps

    entry signs --B--> occurrence signs --Q--> cell demands

and keeps the auxiliary unsigned integer lift distinct from the oriented
character matrix.  Clean words may be solved either in entry coordinates or
with one orientation bit per junk cell.  Dirty words are classified, never
treated as linear UNSAT instances.
"""

from __future__ import annotations

from collections import Counter, deque
from dataclasses import dataclass, replace
from functools import lru_cache
from hashlib import sha256
from itertools import product
import json
from math import log2
from typing import Iterable, Mapping, Sequence

from brent import check_brent, matrix_multiplication_target
from exact_linalg import BaseRing, Z
from gadget_universe import build_universe
from tensor_scheme import Decomposition, MatrixFormat, RankOneTerm


class SignedIncidenceError(ValueError):
    """Malformed word, unsupported dirty solve, or invalid certificate."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise SignedIncidenceError(message)


def _stable_digest(value: object) -> str:
    try:
        payload = json.dumps(
            value, sort_keys=True, separators=(",", ":"), ensure_ascii=True
        ).encode("ascii")
    except (TypeError, ValueError, UnicodeError) as exc:
        raise SignedIncidenceError("signed-incidence data is not canonical JSON") from exc
    return sha256(payload).hexdigest()


@dataclass(frozen=True, order=True)
class Cell:
    """One tensor coordinate in row-major flattened factor coordinates."""

    a: int
    b: int
    c: int

    def as_tuple(self) -> tuple[int, int, int]:
        return self.a, self.b, self.c


@dataclass(frozen=True)
class Box:
    """Canonical nonempty rank-one box with three sorted factor supports."""

    dimension: int
    supports: tuple[tuple[int, ...], tuple[int, ...], tuple[int, ...]]

    def __post_init__(self) -> None:
        _require(type(self.dimension) is int and self.dimension > 0,
                 "box dimension must be a positive integer")
        _require(type(self.supports) is tuple and len(self.supports) == 3,
                 "a box must contain exactly three support tuples")
        maximum = self.dimension * self.dimension
        rebuilt = []
        for support in self.supports:
            _require(type(support) is tuple and bool(support),
                     "every box factor support must be a nonempty tuple")
            _require(all(type(value) is int and 0 <= value < maximum
                         for value in support),
                     "box support coordinate is outside the matrix format")
            _require(support == tuple(sorted(set(support))),
                     "box supports must be sorted and duplicate free")
            rebuilt.append(tuple(support))
        object.__setattr__(self, "supports", tuple(rebuilt))

    @classmethod
    def from_coordinate_supports(
        cls,
        dimension: int,
        supports: Sequence[Iterable[tuple[int, int]]],
    ) -> "Box":
        _require(type(dimension) is int and dimension > 0,
                 "box dimension must be positive")
        supplied = tuple(supports)
        _require(len(supplied) == 3, "a box requires three coordinate supports")
        flattened = []
        for support in supplied:
            coordinates = tuple(support)
            _require(bool(coordinates), "box supports cannot be empty")
            values = []
            for coordinate in coordinates:
                _require(type(coordinate) is tuple and len(coordinate) == 2,
                         "matrix entries must be exact coordinate pairs")
                row, column = coordinate
                _require(type(row) is int and type(column) is int
                         and 0 <= row < dimension and 0 <= column < dimension,
                         "matrix entry is outside the square format")
                values.append(row * dimension + column)
            flattened.append(tuple(sorted(set(values))))
        return cls(dimension, tuple(flattened))  # type: ignore[arg-type]

    @property
    def profile(self) -> tuple[int, int, int]:
        return tuple(map(len, self.supports))  # type: ignore[return-value]

    @property
    def profile_name(self) -> str:
        return "".join(map(str, self.profile))

    @property
    def entry_count(self) -> int:
        return sum(self.profile)

    @property
    def occurrence_count(self) -> int:
        first, second, third = self.profile
        return first * second * third

    @property
    def cells(self) -> tuple[Cell, ...]:
        return tuple(Cell(a, b, c) for a, b, c in product(*self.supports))

    def to_data(self) -> dict[str, object]:
        return {"dimension": self.dimension,
                "supports": [list(support) for support in self.supports]}


@dataclass(frozen=True, order=True)
class EntryVariable:
    term: int
    factor: int
    entry: int

    def to_data(self) -> list[int]:
        return [self.term, self.factor, self.entry]


@dataclass(frozen=True, order=True)
class Occurrence:
    term: int
    local_index: int
    cell: Cell

    def to_data(self) -> list[object]:
        return [self.term, self.local_index, list(self.cell.as_tuple())]


@dataclass(frozen=True)
class IncidenceClassification:
    """Full multiplicity classification; no simple-graph assumption."""

    multiplicities: tuple[tuple[Cell, int], ...]
    goal_violations: tuple[tuple[Cell, int], ...]
    junk_violations: tuple[tuple[Cell, int], ...]
    gf2_target_equal: bool

    @property
    def is_clean(self) -> bool:
        return not self.goal_violations and not self.junk_violations

    @property
    def is_dirty(self) -> bool:
        return not self.is_clean


@dataclass(frozen=True)
class JunkEdge:
    cell: Cell
    first_term: int
    second_term: int
    first_occurrence: int
    second_occurrence: int


@dataclass(frozen=True)
class PinnedMultigraph:
    """Loopless weighted junk multigraph retaining every parallel cell."""

    vertex_count: int
    edges: tuple[JunkEdge, ...]
    pin_counts: tuple[int, ...]
    adjacency_multiplicities: tuple[tuple[int, ...], ...]

    def __post_init__(self) -> None:
        _require(len(self.pin_counts) == self.vertex_count,
                 "pin count does not match graph vertices")
        _require(len(self.adjacency_multiplicities) == self.vertex_count
                 and all(len(row) == self.vertex_count
                         for row in self.adjacency_multiplicities),
                 "junk adjacency matrix has the wrong shape")
        _require(all(edge.first_term != edge.second_term for edge in self.edges),
                 "clean junk incidence cannot create a graph loop")

    @property
    def edge_count(self) -> int:
        return len(self.edges)

    @property
    def has_parallel_edges(self) -> bool:
        return any(self.adjacency_multiplicities[i][j] > 1
                   for i in range(self.vertex_count)
                   for j in range(i + 1, self.vertex_count))

    def components(self) -> tuple[tuple[int, ...], ...]:
        unseen = set(range(self.vertex_count))
        output = []
        while unseen:
            start = min(unseen)
            queue = deque([start])
            component = []
            unseen.remove(start)
            while queue:
                vertex = queue.popleft()
                component.append(vertex)
                neighbors = [other for other in sorted(unseen)
                             if self.adjacency_multiplicities[vertex][other]]
                for other in neighbors:
                    unseen.remove(other)
                    queue.append(other)
            output.append(tuple(component))
        return tuple(output)

    @property
    def unpinned_components(self) -> tuple[tuple[int, ...], ...]:
        return tuple(component for component in self.components()
                     if not any(self.pin_counts[vertex] for vertex in component))


@dataclass(frozen=True)
class SignedIncidenceSystem:
    """Canonical two-stage binary incidence system for one fixed word."""

    dimension: int
    boxes: tuple[Box, ...]
    term_labels: tuple[int | str, ...]
    goal_cells: tuple[Cell, ...]
    entries: tuple[EntryVariable, ...]
    occurrences: tuple[Occurrence, ...]
    cells: tuple[Cell, ...]
    B_rows: tuple[int, ...]
    Q_rows: tuple[int, ...]
    M_rows: tuple[int, ...]
    demand: tuple[int, ...]
    classification: IncidenceClassification
    graph: PinnedMultigraph | None
    dictionary_digest: str
    support_digest: str
    system_digest: str

    @property
    def E_dimension(self) -> int:
        return len(self.entries)

    @property
    def O_dimension(self) -> int:
        return len(self.occurrences)

    @property
    def C_dimension(self) -> int:
        return len(self.cells)

    @property
    def B_rank(self) -> int:
        return _gf2_rank(self.B_rows)

    @property
    def M_rank(self) -> int:
        return _gf2_rank(self.M_rows)

    @property
    def is_clean(self) -> bool:
        return self.classification.is_clean

    def with_demand(self, cell: Cell, value: int) -> "SignedIncidenceSystem":
        """Return the same support with one explicitly changed algebra demand."""

        _require(cell in self.cells, "demand mutation cell is not a system row")
        _require(type(value) is int and value in (0, 1),
                 "binary demand must be zero or one")
        demand = list(self.demand)
        demand[self.cells.index(cell)] = value
        system_digest = _matrix_digest(
            self.M_rows, tuple(demand), self.cells, self.entries,
            self.support_digest,
        )
        return replace(self, demand=tuple(demand), system_digest=system_digest)


def matrix_multiplication_goal_cells(dimension: int) -> tuple[Cell, ...]:
    _require(type(dimension) is int and dimension > 0,
             "matrix dimension must be positive")
    return tuple(sorted(
        Cell(i * dimension + j, j * dimension + k, i * dimension + k)
        for i in range(dimension)
        for j in range(dimension)
        for k in range(dimension)
    ))


def _cell_payload(cells: Sequence[Cell]) -> list[list[int]]:
    return [list(cell.as_tuple()) for cell in cells]


def _matrix_digest(
    rows: Sequence[int],
    demand: Sequence[int],
    cells: Sequence[Cell],
    entries: Sequence[EntryVariable],
    support_digest: str,
) -> str:
    return _stable_digest({
        "support_digest": support_digest,
        "cell_order": _cell_payload(cells),
        "entry_order": [entry.to_data() for entry in entries],
        "rows": list(rows),
        "demand": list(demand),
    })


def _label_payload(label: int | str) -> dict[str, object]:
    return {"type": "int" if type(label) is int else "str", "value": label}


def _support_digest(
    dimension: int,
    dictionary_digest: str,
    labels: Sequence[int | str],
    boxes: Sequence[Box],
    goals: Sequence[Cell],
) -> str:
    return _stable_digest({
        "dimension": dimension,
        "dictionary_digest": dictionary_digest,
        "term_labels": [_label_payload(label) for label in labels],
        "boxes": [box.to_data() for box in boxes],
        "goal_cells": _cell_payload(goals),
    })


def build_signed_incidence(
    boxes: Sequence[Box],
    goal_cells: Iterable[Cell],
    *,
    term_labels: Sequence[int | str] | None = None,
    dictionary_digest: str | None = None,
    demand_overrides: Mapping[Cell, int] | None = None,
) -> SignedIncidenceSystem:
    """Build ``E_W``, ``O_W``, ``C_W``, ``B_W``, ``Q_W``, and ``M_W``.

    The box order is the declared canonical word order.  Labels must be sorted
    and distinct so a certificate cannot be replayed against a reordered word.
    """

    canonical_boxes = tuple(boxes)
    _require(bool(canonical_boxes) and all(type(box) is Box for box in canonical_boxes),
             "a signed-incidence word requires canonical Box records")
    dimension = canonical_boxes[0].dimension
    _require(all(box.dimension == dimension for box in canonical_boxes),
             "all word boxes must have one dimension")
    _require(len(set(canonical_boxes)) == len(canonical_boxes),
             "duplicate boxes are outside the canonical word locus")
    if term_labels is None:
        labels: tuple[int | str, ...] = tuple(range(len(canonical_boxes)))
    else:
        labels = tuple(term_labels)
        _require(len(labels) == len(canonical_boxes),
                 "term labels do not match the word length")
        _require(all(type(label) in (int, str) for label in labels),
                 "term labels must be exact integers or strings")
        _require(len(set(labels)) == len(labels), "term labels must be distinct")
        _require(all(type(label) is type(labels[0]) for label in labels),
                 "term labels must use one canonical primitive type")
        _require(labels == tuple(sorted(labels)), "term labels must be sorted")

    goals = tuple(sorted(set(goal_cells)))
    _require(all(type(cell) is Cell for cell in goals),
             "goal coordinates require canonical Cell records")
    maximum = dimension * dimension
    _require(all(0 <= value < maximum for cell in goals for value in cell.as_tuple()),
             "goal cell is outside the tensor format")

    entries = []
    entry_index: dict[tuple[int, int, int], int] = {}
    occurrences = []
    B_rows = []
    occurrence_indices_by_cell: dict[Cell, list[int]] = {}
    occurrence_indices_by_term: list[list[int]] = [[] for _ in canonical_boxes]
    for term, box in enumerate(canonical_boxes):
        for factor, support in enumerate(box.supports):
            for entry in support:
                index = len(entries)
                entries.append(EntryVariable(term, factor, entry))
                entry_index[(term, factor, entry)] = index
        for local_index, cell in enumerate(box.cells):
            occurrence = Occurrence(term, local_index, cell)
            occurrence_index = len(occurrences)
            occurrences.append(occurrence)
            occurrence_indices_by_term[term].append(occurrence_index)
            occurrence_indices_by_cell.setdefault(cell, []).append(occurrence_index)
            row = 0
            for factor, entry in enumerate(cell.as_tuple()):
                row ^= 1 << entry_index[(term, factor, entry)]
            B_rows.append(row)

    touched_cells = set(occurrence_indices_by_cell)
    all_cells = tuple(sorted(touched_cells | set(goals)))
    Q_rows = []
    M_rows = []
    multiplicity_pairs = []
    goal_violations = []
    junk_violations = []
    demand = []
    overrides = {} if demand_overrides is None else dict(demand_overrides)
    _require(all(type(cell) is Cell and type(value) is int and value in (0, 1)
                 for cell, value in overrides.items()),
             "demand overrides require canonical cells and binary values")
    _require(set(overrides) <= set(all_cells),
             "a demand override names a cell outside the system")
    goal_set = set(goals)
    for cell in all_cells:
        incidence = occurrence_indices_by_cell.get(cell, [])
        multiplicity = len(incidence)
        multiplicity_pairs.append((cell, multiplicity))
        qrow = sum(1 << occurrence for occurrence in incidence)
        Q_rows.append(qrow)
        mrow = 0
        for occurrence in incidence:
            mrow ^= B_rows[occurrence]
        M_rows.append(mrow)
        is_goal = cell in goal_set
        if is_goal and multiplicity != 1:
            goal_violations.append((cell, multiplicity))
        if not is_goal and multiplicity not in (0, 2):
            junk_violations.append((cell, multiplicity))
        demand.append(overrides.get(cell, 0 if is_goal else 1))

    gf2_target_equal = all(
        (multiplicity & 1) == (1 if cell in goal_set else 0)
        for cell, multiplicity in multiplicity_pairs
    )
    classification = IncidenceClassification(
        tuple(multiplicity_pairs), tuple(goal_violations),
        tuple(junk_violations), gf2_target_equal,
    )

    graph = None
    if classification.is_clean:
        pin_counts = [0] * len(canonical_boxes)
        edges = []
        adjacency = [[0] * len(canonical_boxes) for _ in canonical_boxes]
        for cell in all_cells:
            incidence = occurrence_indices_by_cell.get(cell, [])
            if cell in goal_set:
                occurrence = incidence[0]
                pin_counts[occurrences[occurrence].term] += 1
                continue
            first, second = sorted(incidence)
            first_term = occurrences[first].term
            second_term = occurrences[second].term
            _require(first_term != second_term,
                     "one canonical box cannot occur twice at one cell")
            if first_term > second_term:
                first, second = second, first
                first_term, second_term = second_term, first_term
            edges.append(JunkEdge(cell, first_term, second_term, first, second))
            adjacency[first_term][second_term] += 1
            adjacency[second_term][first_term] += 1
        graph = PinnedMultigraph(
            len(canonical_boxes), tuple(edges), tuple(pin_counts),
            tuple(tuple(row) for row in adjacency),
        )

    if dictionary_digest is None:
        dictionary_id = _stable_digest({
            "kind": "custom_selected_boxes",
            "dimension": dimension,
            "boxes": [box.to_data() for box in canonical_boxes],
        })
    else:
        _require(type(dictionary_digest) is str and len(dictionary_digest) == 64,
                 "dictionary digest must be a SHA-256 string")
        dictionary_id = dictionary_digest
    support_digest = _support_digest(
        dimension, dictionary_id, labels, canonical_boxes, goals,
    )
    system_digest = _matrix_digest(
        M_rows, demand, all_cells, entries, support_digest,
    )
    return SignedIncidenceSystem(
        dimension, canonical_boxes, labels, goals, tuple(entries),
        tuple(occurrences), all_cells, tuple(B_rows), tuple(Q_rows),
        tuple(M_rows), tuple(demand), classification, graph, dictionary_id,
        support_digest, system_digest,
    )


@lru_cache(maxsize=None)
def _cap2_gadgets(dimension: int) -> tuple[object, ...]:
    gadgets, _, _, _, *_ = build_universe(dimension, cap=2)
    return tuple(gadgets)


@lru_cache(maxsize=None)
def cap2_dictionary_digest(dimension: int) -> str:
    gadgets = _cap2_gadgets(dimension)
    digest = sha256()
    digest.update(f"cap2-square-dictionary-v1:{dimension}:".encode("ascii"))
    for gadget in gadgets:
        box = Box.from_coordinate_supports(dimension, gadget)
        digest.update(json.dumps(
            box.to_data(), sort_keys=True, separators=(",", ":")
        ).encode("ascii"))
        digest.update(b"\n")
    return digest.hexdigest()


def system_from_cap2_indices(
    dimension: int,
    indices: Iterable[int],
) -> SignedIncidenceSystem:
    values = tuple(indices)
    _require(all(type(value) is int for value in values),
             "dictionary indices must be integers")
    _require(values == tuple(sorted(set(values))),
             "dictionary indices must be sorted and distinct")
    gadgets = _cap2_gadgets(dimension)
    _require(all(0 <= value < len(gadgets) for value in values),
             "dictionary index is out of range")
    boxes = tuple(Box.from_coordinate_supports(dimension, gadgets[value])
                  for value in values)
    return build_signed_incidence(
        boxes,
        matrix_multiplication_goal_cells(dimension),
        term_labels=values,
        dictionary_digest=cap2_dictionary_digest(dimension),
    )


def classify_incidence(system: SignedIncidenceSystem) -> IncidenceClassification:
    _require(type(system) is SignedIncidenceSystem,
             "classification requires a signed-incidence system")
    return system.classification


def _gf2_rank(rows: Iterable[int]) -> int:
    basis: dict[int, int] = {}
    for supplied in rows:
        value = supplied
        while value:
            pivot = value.bit_length() - 1
            if pivot in basis:
                value ^= basis[pivot]
            else:
                basis[pivot] = value
                break
    return len(basis)


@dataclass(frozen=True)
class _LinearSolution:
    feasible: bool
    rank: int
    particular: int | None
    kernel_basis: tuple[int, ...]
    dependency: int | None


def _solve_binary(rows: Sequence[int], rhs: Sequence[int], width: int) -> _LinearSolution:
    _require(len(rows) == len(rhs), "binary matrix and demand lengths differ")
    _require(type(width) is int and width >= 0, "binary matrix width is invalid")
    work_rows = list(rows)
    work_rhs = list(rhs)
    combinations = [1 << index for index in range(len(rows))]
    pivot_rows: dict[int, int] = {}
    rank = 0
    for column in range(width):
        pivot = next((row for row in range(rank, len(work_rows))
                      if (work_rows[row] >> column) & 1), None)
        if pivot is None:
            continue
        work_rows[rank], work_rows[pivot] = work_rows[pivot], work_rows[rank]
        work_rhs[rank], work_rhs[pivot] = work_rhs[pivot], work_rhs[rank]
        combinations[rank], combinations[pivot] = combinations[pivot], combinations[rank]
        for row in range(len(work_rows)):
            if row != rank and ((work_rows[row] >> column) & 1):
                work_rows[row] ^= work_rows[rank]
                work_rhs[row] ^= work_rhs[rank]
                combinations[row] ^= combinations[rank]
        pivot_rows[column] = rank
        rank += 1
    dependency = next((combinations[row] for row in range(rank, len(work_rows))
                       if work_rows[row] == 0 and work_rhs[row]), None)
    free = tuple(column for column in range(width) if column not in pivot_rows)
    kernel = []
    for free_column in free:
        vector = 1 << free_column
        for pivot_column, row in pivot_rows.items():
            if (work_rows[row] >> free_column) & 1:
                vector ^= 1 << pivot_column
        kernel.append(vector)
    if dependency is not None:
        return _LinearSolution(False, rank, None, tuple(kernel), dependency)
    particular = 0
    for pivot_column, row in pivot_rows.items():
        if work_rhs[row]:
            particular ^= 1 << pivot_column
    return _LinearSolution(True, rank, particular, tuple(kernel), None)


def _parity(value: int) -> int:
    return value.bit_count() & 1


def _apply_rows(rows: Sequence[int], vector: int) -> int:
    output = 0
    for index, row in enumerate(rows):
        if _parity(row & vector):
            output ^= 1 << index
    return output


@dataclass(frozen=True)
class ChargedDependencyCertificate:
    """Replayable ``y M = 0, y b = 1`` certificate with exact bindings."""

    row_bits: int
    cell_order: tuple[Cell, ...]
    entry_order: tuple[EntryVariable, ...]
    occurrence_order: tuple[Occurrence, ...]
    dictionary_digest: str
    support_digest: str
    system_digest: str
    certificate_digest: str = ""

    def __post_init__(self) -> None:
        _require(type(self.row_bits) is int and self.row_bits >= 0,
                 "dependency row vector must be a nonnegative bit mask")
        expected = _stable_digest({
            "row_bits": self.row_bits,
            "cell_order": _cell_payload(self.cell_order),
            "entry_order": [entry.to_data() for entry in self.entry_order],
            "occurrence_order": [occurrence.to_data()
                                 for occurrence in self.occurrence_order],
            "dictionary_digest": self.dictionary_digest,
            "support_digest": self.support_digest,
            "system_digest": self.system_digest,
        })
        if self.certificate_digest:
            _require(self.certificate_digest == expected,
                     "charged-dependency certificate digest changed")
        else:
            object.__setattr__(self, "certificate_digest", expected)


def _charged_certificate(
    system: SignedIncidenceSystem, dependency: int,
) -> ChargedDependencyCertificate:
    return ChargedDependencyCertificate(
        dependency, system.cells, system.entries, system.occurrences,
        system.dictionary_digest, system.support_digest, system.system_digest,
    )


def verify_charged_dependency(
    system: SignedIncidenceSystem,
    certificate: ChargedDependencyCertificate,
) -> bool:
    _require(type(system) is SignedIncidenceSystem
             and type(certificate) is ChargedDependencyCertificate,
             "charged-dependency replay requires exact typed objects")
    expected_support_digest = _support_digest(
        system.dimension, system.dictionary_digest, system.term_labels,
        system.boxes, system.goal_cells,
    )
    _require(system.support_digest == expected_support_digest,
             "signed-incidence support binding was mutated")
    expected_system_digest = _matrix_digest(
        system.M_rows, system.demand, system.cells, system.entries,
        system.support_digest,
    )
    _require(system.system_digest == expected_system_digest,
             "signed-incidence matrix or demand binding was mutated")
    expected_certificate_digest = _stable_digest({
        "row_bits": certificate.row_bits,
        "cell_order": _cell_payload(certificate.cell_order),
        "entry_order": [entry.to_data() for entry in certificate.entry_order],
        "occurrence_order": [occurrence.to_data()
                             for occurrence in certificate.occurrence_order],
        "dictionary_digest": certificate.dictionary_digest,
        "support_digest": certificate.support_digest,
        "system_digest": certificate.system_digest,
    })
    _require(certificate.certificate_digest == expected_certificate_digest,
             "charged-dependency certificate payload was mutated")
    _require(certificate.cell_order == system.cells,
             "charged dependency is bound to a different cell order")
    _require(certificate.entry_order == system.entries,
             "charged dependency is bound to a different entry order")
    _require(certificate.occurrence_order == system.occurrences,
             "charged dependency is bound to a different occurrence order")
    _require(certificate.dictionary_digest == system.dictionary_digest
             and certificate.support_digest == system.support_digest
             and certificate.system_digest == system.system_digest,
             "charged dependency is bound to a different word or demand")
    _require(certificate.row_bits < (1 << len(system.cells)),
             "charged dependency names a nonexistent row")
    combined = 0
    charge = 0
    for row_index, (row, value) in enumerate(zip(system.M_rows, system.demand)):
        if (certificate.row_bits >> row_index) & 1:
            combined ^= row
            charge ^= value
    _require(combined == 0, "certificate vector is not a left dependency")
    _require(charge == 1, "certificate dependency is not charged")
    return True


@dataclass(frozen=True)
class SignSolveResult:
    solver: str
    feasible: bool
    rank: int
    entry_bits: int | None
    occurrence_bits: int | None
    kernel_basis: tuple[int, ...]
    reduced_rank: int | None
    charged_dependency: ChargedDependencyCertificate | None
    dictionary_digest: str
    support_digest: str
    system_digest: str
    matrix_digest: str
    row_order_digest: str
    variable_order_digest: str

    @property
    def kernel_dimension(self) -> int:
        return len(self.kernel_basis)


def _require_clean(system: SignedIncidenceSystem) -> None:
    _require(type(system) is SignedIncidenceSystem,
             "sign solving requires a signed-incidence system")
    _require(system.is_clean,
             "dirty incidence is nonlinear and cannot be reported as linear UNSAT")


def solve_entry(system: SignedIncidenceSystem) -> SignSolveResult:
    """Solve ``M_W x=b_W`` in entry coordinates with a charged failure proof."""

    _require_clean(system)
    solved = _solve_binary(system.M_rows, system.demand, system.E_dimension)
    dependency = None
    occurrence_bits = None
    if solved.feasible:
        _require(solved.particular is not None, "feasible binary solve lost its witness")
        occurrence_bits = _apply_rows(system.B_rows, solved.particular)
        _require(_apply_rows(system.M_rows, solved.particular)
                 == sum(value << index for index, value in enumerate(system.demand)),
                 "entry solver returned a false sign assignment")
    else:
        _require(solved.dependency is not None,
                 "infeasible binary solve lost its dependency")
        dependency = _charged_certificate(system, solved.dependency)
        verify_charged_dependency(system, dependency)
    return SignSolveResult(
        "entry", solved.feasible, solved.rank, solved.particular,
        occurrence_bits, solved.kernel_basis, None, dependency,
        system.dictionary_digest, system.support_digest, system.system_digest,
        system.system_digest,
        _stable_digest(_cell_payload(system.cells)),
        _stable_digest([entry.to_data() for entry in system.entries]),
    )


@dataclass(frozen=True)
class LocalFlatness:
    profile: tuple[int, int, int]
    occurrence_count: int
    entry_count: int
    B_rows: tuple[int, ...]
    rectangle_rows: tuple[int, ...]
    curvature_codimension: int

    @property
    def B_rank(self) -> int:
        return _gf2_rank(self.B_rows)

    def is_flat(self, state: int) -> bool:
        _require(type(state) is int and 0 <= state < (1 << self.occurrence_count),
                 "local occurrence state is outside the box")
        return all(_parity(row & state) == 0 for row in self.rectangle_rows)

    def occurrence_state(self, entry_bits: int) -> int:
        _require(type(entry_bits) is int and 0 <= entry_bits < (1 << self.entry_count),
                 "local entry state is outside the box")
        return _apply_rows(self.B_rows, entry_bits)

    def right_inverse(self, state: int) -> int:
        """Canonical recovery with the first B and C entries gauge-fixed to zero."""

        _require(self.is_flat(state), "right inverse requires a flat occurrence state")
        a_size, b_size, c_size = self.profile

        def ordinal(i: int, j: int, k: int) -> int:
            return (i * b_size + j) * c_size + k

        output = 0
        base = (state >> ordinal(0, 0, 0)) & 1
        for i in range(a_size):
            if (state >> ordinal(i, 0, 0)) & 1:
                output ^= 1 << i
        b_offset = a_size
        for j in range(b_size):
            value = ((state >> ordinal(0, j, 0)) & 1) ^ base
            if value:
                output ^= 1 << (b_offset + j)
        c_offset = a_size + b_size
        for k in range(c_size):
            value = ((state >> ordinal(0, 0, k)) & 1) ^ base
            if value:
                output ^= 1 << (c_offset + k)
        _require(self.occurrence_state(output) == state,
                 "canonical local right inverse failed")
        return output

    @property
    def term_gauges(self) -> tuple[int, int]:
        a_size, b_size, c_size = self.profile
        a = (1 << a_size) - 1
        b = ((1 << b_size) - 1) << a_size
        c = ((1 << c_size) - 1) << (a_size + b_size)
        return a ^ b, a ^ c


@lru_cache(maxsize=None)
def local_flatness(profile: tuple[int, int, int]) -> LocalFlatness:
    _require(type(profile) is tuple and len(profile) == 3
             and all(type(value) is int and value > 0 for value in profile),
             "local profile requires three positive integers")
    a_size, b_size, c_size = profile
    entry_count = sum(profile)
    occurrence_count = a_size * b_size * c_size

    def ordinal(i: int, j: int, k: int) -> int:
        return (i * b_size + j) * c_size + k

    B_rows = []
    for i in range(a_size):
        for j in range(b_size):
            for k in range(c_size):
                B_rows.append(
                    (1 << i)
                    ^ (1 << (a_size + j))
                    ^ (1 << (a_size + b_size + k))
                )
    rectangle_rows = []
    for i in range(a_size):
        for j in range(b_size):
            for k in range(c_size):
                if (i != 0) + (j != 0) + (k != 0) < 2:
                    continue
                row = 0
                for position in (
                    ordinal(i, j, k), ordinal(i, 0, 0),
                    ordinal(0, j, 0), ordinal(0, 0, k),
                ):
                    row ^= 1 << position
                rectangle_rows.append(row)
    curvature = occurrence_count - (entry_count - 2)
    _require(len(rectangle_rows) == curvature
             and _gf2_rank(rectangle_rows) == curvature,
             "canonical rectangle-flatness basis has the wrong codimension")
    result = LocalFlatness(
        profile, occurrence_count, entry_count,
        tuple(B_rows), tuple(rectangle_rows), curvature,
    )
    _require(result.B_rank == entry_count - 2,
             "local occurrence map has the wrong rank")
    return result


def local_rectangle_flatness(box: Box) -> LocalFlatness:
    _require(type(box) is Box, "local flatness requires a Box")
    return local_flatness(box.profile)


@dataclass(frozen=True)
class LocalCostState:
    occurrence_state: int
    weight_enumerator: tuple[tuple[int, int], ...]
    minimum_cost: int
    minimum_multiplicity: int
    canonical_entry_bits: int


@dataclass(frozen=True)
class LocalCostTable:
    profile: tuple[int, int, int]
    states: tuple[LocalCostState, ...]

    def for_state(self, occurrence_state: int) -> LocalCostState:
        for state in self.states:
            if state.occurrence_state == occurrence_state:
                return state
        raise SignedIncidenceError("occurrence state is not rectangle flat")


@lru_cache(maxsize=None)
def local_cost_table(profile: tuple[int, int, int]) -> LocalCostTable:
    flatness = local_flatness(profile)
    histograms: dict[int, Counter[int]] = {}
    representatives: dict[tuple[int, int], int] = {}
    for entry_bits in range(1 << flatness.entry_count):
        state = flatness.occurrence_state(entry_bits)
        histogram = histograms.setdefault(state, Counter())
        weight = entry_bits.bit_count()
        histogram[weight] += 1
        representatives.setdefault((state, weight), entry_bits)
    flat_states = {state for state in range(1 << flatness.occurrence_count)
                   if flatness.is_flat(state)}
    _require(set(histograms) == flat_states,
             "entry image differs from the rectangle-flat state set")
    output = []
    for state in sorted(histograms):
        histogram = histograms[state]
        minimum = min(histogram)
        _require(sum(histogram.values()) == 4,
                 "local gauge fiber is not the expected four points")
        right_inverse = flatness.right_inverse(state)
        _require(flatness.occurrence_state(right_inverse) == state,
                 "local cost table right inverse failed")
        output.append(LocalCostState(
            state, tuple(sorted(histogram.items())), minimum,
            histogram[minimum], representatives[(state, minimum)],
        ))
    return LocalCostTable(profile, tuple(output))


@dataclass(frozen=True)
class _ReducedSystem:
    rows: tuple[int, ...]
    rhs: tuple[int, ...]
    edge_count: int
    occurrence_constants: tuple[int, ...]
    occurrence_edge_rows: tuple[int, ...]

    def occurrence_bits(self, edge_bits: int) -> int:
        output = 0
        for occurrence, (constant, row) in enumerate(zip(
            self.occurrence_constants, self.occurrence_edge_rows
        )):
            if constant ^ _parity(row & edge_bits):
                output ^= 1 << occurrence
        return output


def _reduced_system(system: SignedIncidenceSystem) -> _ReducedSystem:
    _require_clean(system)
    graph = system.graph
    _require(graph is not None, "clean system lost its pinned multigraph")
    constants = [0] * system.O_dimension
    edge_rows = [0] * system.O_dimension
    demand_by_cell = dict(zip(system.cells, system.demand))
    goal_set = set(system.goal_cells)
    for occurrence_index, occurrence in enumerate(system.occurrences):
        if occurrence.cell in goal_set:
            constants[occurrence_index] = demand_by_cell[occurrence.cell]
    for edge_index, edge in enumerate(graph.edges):
        edge_rows[edge.first_occurrence] = 1 << edge_index
        edge_rows[edge.second_occurrence] = 1 << edge_index
        constants[edge.second_occurrence] = demand_by_cell[edge.cell]

    occurrence_by_term = [[] for _ in system.boxes]
    for occurrence_index, occurrence in enumerate(system.occurrences):
        occurrence_by_term[occurrence.term].append(occurrence_index)
    rows = []
    rhs = []
    for term, box in enumerate(system.boxes):
        flatness = local_rectangle_flatness(box)
        local_occurrences = occurrence_by_term[term]
        _require(len(local_occurrences) == box.occurrence_count,
                 "term occurrence order changed")
        for rectangle in flatness.rectangle_rows:
            row = 0
            constant = 0
            for local_index, global_occurrence in enumerate(local_occurrences):
                if (rectangle >> local_index) & 1:
                    row ^= edge_rows[global_occurrence]
                    constant ^= constants[global_occurrence]
            rows.append(row)
            rhs.append(constant)
    return _ReducedSystem(
        tuple(rows), tuple(rhs), graph.edge_count,
        tuple(constants), tuple(edge_rows),
    )


def _local_state(system: SignedIncidenceSystem, occurrence_bits: int, term: int) -> int:
    state = 0
    for occurrence_index, occurrence in enumerate(system.occurrences):
        if occurrence.term == term and ((occurrence_bits >> occurrence_index) & 1):
            state ^= 1 << occurrence.local_index
    return state


def _entries_from_occurrences(
    system: SignedIncidenceSystem, occurrence_bits: int,
) -> int:
    output = 0
    offsets = []
    cursor = 0
    for box in system.boxes:
        offsets.append(cursor)
        cursor += box.entry_count
    _require(cursor == system.E_dimension, "entry variable blocks are not contiguous")
    for term, box in enumerate(system.boxes):
        flatness = local_rectangle_flatness(box)
        state = _local_state(system, occurrence_bits, term)
        local_entries = flatness.right_inverse(state)
        output ^= local_entries << offsets[term]
    _require(_apply_rows(system.B_rows, output) == occurrence_bits,
             "local reconstruction changed occurrence signs")
    return output


def _term_gauge_basis(system: SignedIncidenceSystem) -> tuple[int, ...]:
    output = []
    offset = 0
    for box in system.boxes:
        first, second = local_rectangle_flatness(box).term_gauges
        output.extend((first << offset, second << offset))
        offset += box.entry_count
    return tuple(output)


def solve_occurrence(system: SignedIncidenceSystem) -> SignSolveResult:
    """Solve clean signs with one bit per junk cell plus local flatness."""

    _require_clean(system)
    reduced = _reduced_system(system)
    solved = _solve_binary(reduced.rows, reduced.rhs, reduced.edge_count)
    dependency = None
    entry_bits = occurrence_bits = None
    lifted_kernel = list(_term_gauge_basis(system))
    for vector in solved.kernel_basis:
        occurrence_delta = reduced.occurrence_bits(vector) ^ reduced.occurrence_bits(0)
        lifted_kernel.append(_entries_from_occurrences(system, occurrence_delta))
    if solved.feasible:
        _require(solved.particular is not None, "reduced solver lost its witness")
        occurrence_bits = reduced.occurrence_bits(solved.particular)
        entry_bits = _entries_from_occurrences(system, occurrence_bits)
        expected = sum(value << index for index, value in enumerate(system.demand))
        _require(_apply_rows(system.M_rows, entry_bits) == expected,
                 "occurrence solver returned a false entry reconstruction")
    else:
        entry_result = solve_entry(system)
        _require(not entry_result.feasible and entry_result.charged_dependency is not None,
                 "entry and occurrence feasibility disagree")
        dependency = entry_result.charged_dependency
    rank = system.E_dimension - len(lifted_kernel)
    _require(rank == system.M_rank,
             "reduced kernel reconstruction has the wrong dimension")
    return SignSolveResult(
        "occurrence", solved.feasible, rank, entry_bits, occurrence_bits,
        tuple(lifted_kernel), solved.rank, dependency,
        system.dictionary_digest, system.support_digest, system.system_digest,
        system.system_digest,
        _stable_digest(_cell_payload(system.cells)),
        _stable_digest([entry.to_data() for entry in system.entries]),
    )


def solve_clean_signs(
    system: SignedIncidenceSystem, *, solver: str = "occurrence",
) -> SignSolveResult:
    _require(solver in {"entry", "occurrence"},
             "solver must be entry or occurrence")
    return solve_entry(system) if solver == "entry" else solve_occurrence(system)


def _convolve(left: Counter[int], right: Mapping[int, int]) -> Counter[int]:
    output: Counter[int] = Counter()
    for left_weight, left_count in left.items():
        for right_weight, right_count in right.items():
            output[left_weight + right_weight] += left_count * right_count
    return output


@dataclass(frozen=True)
class BudgetClass:
    occurrence_bits: int
    minimum_weight: int
    minimum_multiplicity: int
    weight_enumerator: tuple[tuple[int, int], ...]


@dataclass(frozen=True)
class BudgetEnumeration:
    beta: int
    minimizer_count: int
    occurrence_class_count: int
    classes: tuple[BudgetClass, ...]
    full_weight_enumerator: tuple[tuple[int, int], ...]


def enumerate_budget(
    system: SignedIncidenceSystem,
    *,
    max_occurrence_classes: int = 1 << 20,
) -> BudgetEnumeration:
    """Enumerate the gauge-quotient occurrence coset and local cost products."""

    _require_clean(system)
    _require(type(max_occurrence_classes) is int and max_occurrence_classes > 0,
             "occurrence-class ceiling must be positive")
    reduced = _reduced_system(system)
    solved = _solve_binary(reduced.rows, reduced.rhs, reduced.edge_count)
    _require(solved.feasible and solved.particular is not None,
             "a clean infeasible system has no sign budget")
    class_count = 1 << len(solved.kernel_basis)
    _require(class_count <= max_occurrence_classes,
             "occurrence-class enumeration exceeds the declared ceiling")
    classes = []
    total: Counter[int] = Counter()
    for selector in range(class_count):
        edge_bits = solved.particular
        for index, basis in enumerate(solved.kernel_basis):
            if (selector >> index) & 1:
                edge_bits ^= basis
        occurrence_bits = reduced.occurrence_bits(edge_bits)
        polynomial: Counter[int] = Counter({0: 1})
        for term, box in enumerate(system.boxes):
            state = _local_state(system, occurrence_bits, term)
            local = local_cost_table(box.profile).for_state(state)
            polynomial = _convolve(polynomial, dict(local.weight_enumerator))
        minimum = min(polynomial)
        classes.append(BudgetClass(
            occurrence_bits, minimum, polynomial[minimum],
            tuple(sorted(polynomial.items())),
        ))
        total.update(polynomial)
    beta = min(total)
    return BudgetEnumeration(
        beta, total[beta], len(classes), tuple(classes), tuple(sorted(total.items()))
    )


@dataclass(frozen=True)
class AuxiliaryUnsignedMatrix:
    """The all-positive integer lift ``M_W^+``; not a torus character map."""

    rows: tuple[tuple[int, ...], ...]


@dataclass(frozen=True)
class OrientedCharacterMatrix:
    """The oriented integer character matrix ``tilde M_W``."""

    rows: tuple[tuple[int, ...], ...]


def auxiliary_unsigned_matrix(system: SignedIncidenceSystem) -> AuxiliaryUnsignedMatrix:
    _require(type(system) is SignedIncidenceSystem,
             "integer matrix construction requires a signed-incidence system")
    rows = tuple(tuple((row >> column) & 1 for column in range(system.E_dimension))
                 for row in system.M_rows)
    return AuxiliaryUnsignedMatrix(rows)


def oriented_character_matrix(system: SignedIncidenceSystem) -> OrientedCharacterMatrix:
    _require_clean(system)
    goal_set = set(system.goal_cells)
    rows = []
    for cell, qrow in zip(system.cells, system.Q_rows):
        incidence = [index for index in range(system.O_dimension)
                     if (qrow >> index) & 1]
        dense = [0] * system.E_dimension
        if cell in goal_set:
            signs = (1,)
        else:
            signs = (1, -1)
        _require(len(incidence) == len(signs),
                 "oriented matrix requires clean cell incidence")
        for sign, occurrence_index in zip(signs, incidence):
            row = system.B_rows[occurrence_index]
            for column in range(system.E_dimension):
                if (row >> column) & 1:
                    dense[column] = sign
        rows.append(tuple(dense))
    return OrientedCharacterMatrix(tuple(rows))


@dataclass(frozen=True)
class GramForms:
    signed_grounded: tuple[tuple[int, ...], ...]
    unsigned_support: tuple[tuple[int, ...], ...]
    mod_two_agree: bool
    unpinned_components: tuple[tuple[int, ...], ...]


def gram_forms(system: SignedIncidenceSystem) -> GramForms:
    _require_clean(system)
    graph = system.graph
    _require(graph is not None, "clean system lost its graph")
    size = graph.vertex_count
    signed = [[0] * size for _ in range(size)]
    unsigned = [[0] * size for _ in range(size)]
    for vertex in range(size):
        degree = sum(graph.adjacency_multiplicities[vertex])
        diagonal = degree + graph.pin_counts[vertex]
        signed[vertex][vertex] = unsigned[vertex][vertex] = diagonal
        for other in range(size):
            if other == vertex:
                continue
            multiplicity = graph.adjacency_multiplicities[vertex][other]
            signed[vertex][other] = -multiplicity
            unsigned[vertex][other] = multiplicity
    agree = all((signed[i][j] - unsigned[i][j]) % 2 == 0
                for i in range(size) for j in range(size))
    return GramForms(
        tuple(tuple(row) for row in signed),
        tuple(tuple(row) for row in unsigned),
        agree, graph.unpinned_components,
    )


def construct_unit_realization(
    system: SignedIncidenceSystem,
    solution: SignSolveResult | None = None,
    *,
    matrix_format: MatrixFormat | None = None,
) -> Decomposition:
    """Construct and coefficientwise verify a unit-magnitude exact realization."""

    _require_clean(system)
    solved = solve_occurrence(system) if solution is None else solution
    _require(type(solved) is SignSolveResult and solved.feasible
             and solved.entry_bits is not None,
             "unit realization requires a feasible bound sign solution")
    _require(solved.support_digest == system.support_digest
             and solved.system_digest == system.system_digest
             and solved.dictionary_digest == system.dictionary_digest,
             "sign solution is bound to another word")
    expected_format = MatrixFormat(system.dimension, system.dimension, system.dimension)
    target_format = expected_format if matrix_format is None else matrix_format
    _require(target_format == expected_format,
             "unit realization matrix format disagrees with the boxes")
    _require(system.goal_cells == matrix_multiplication_goal_cells(system.dimension),
             "unit realization target is not the canonical multiplication tensor")
    signs = tuple(-1 if (solved.entry_bits >> index) & 1 else 1
                  for index in range(system.E_dimension))
    if (system.dimension == 3
            and all(type(label) is int for label in system.term_labels)
            and system.dictionary_digest == cap2_dictionary_digest(3)):
        from u3_search import decomposition_from_indices
        decomposition = decomposition_from_indices(
            system.term_labels, ring=Z, entry_signs=signs,
        )
    else:
        space = target_format.tensor_space(Z)
        terms = []
        cursor = 0
        for box in system.boxes:
            factors = []
            for support in box.supports:
                vector = [0] * (system.dimension * system.dimension)
                for entry in support:
                    vector[entry] = signs[cursor]
                    cursor += 1
                factors.append(tuple(vector))
            terms.append(RankOneTerm(space, tuple(factors)))
        _require(cursor == len(signs), "unit realization left unused signs")
        decomposition = Decomposition(space, tuple(terms))
    _require(decomposition.is_nonzero_presentation,
             "unit realization contains a zero term")
    _require(check_brent(
        decomposition, matrix_multiplication_target(target_format, Z)
    ).valid, "unit sign solution failed exact coefficientwise Brent verification")
    return decomposition


__all__ = [
    "AuxiliaryUnsignedMatrix", "Box", "BudgetClass", "BudgetEnumeration",
    "Cell", "ChargedDependencyCertificate", "EntryVariable", "GramForms",
    "IncidenceClassification", "JunkEdge", "LocalCostState",
    "LocalCostTable", "LocalFlatness", "Occurrence",
    "OrientedCharacterMatrix", "PinnedMultigraph", "SignSolveResult",
    "SignedIncidenceError", "SignedIncidenceSystem", "auxiliary_unsigned_matrix",
    "build_signed_incidence", "cap2_dictionary_digest", "classify_incidence",
    "construct_unit_realization", "enumerate_budget", "gram_forms",
    "local_cost_table", "local_flatness", "local_rectangle_flatness",
    "matrix_multiplication_goal_cells", "oriented_character_matrix",
    "solve_clean_signs", "solve_entry", "solve_occurrence",
    "system_from_cap2_indices", "verify_charged_dependency",
]
