"""Import-safe exact fixtures for the Plan-6 signed-incidence engine."""

from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache

from brent import check_brent, matrix_multiplication_target, strassen_decomposition
from exact_linalg import Z
from gadget_universe import build_universe
from signed_incidence import (
    Box,
    Cell,
    SignedIncidenceSystem,
    build_signed_incidence,
    system_from_cap2_indices,
)
from tensor_scheme import Decomposition, MatrixFormat
from u3_search import decomposition_from_indices


@dataclass(frozen=True)
class U3Fixture:
    name: str
    indices: tuple[int, ...]
    decomposition: Decomposition

    def __post_init__(self) -> None:
        if self.indices != tuple(sorted(set(self.indices))):
            raise ValueError("U3 fixture indices are not canonical")
        if self.decomposition.slot_count != len(self.indices):
            raise ValueError("U3 fixture term/index counts differ")
        target = matrix_multiplication_target(MatrixFormat(3, 3, 3), Z)
        if not self.decomposition.is_nonzero_presentation:
            raise ValueError("U3 fixture contains a zero term")
        if not check_brent(self.decomposition, target).valid:
            raise ValueError("U3 fixture fails exact integer Brent verification")

    @property
    def system(self) -> SignedIncidenceSystem:
        return system_from_cap2_indices(3, self.indices)


@lru_cache(maxsize=1)
def _u3_box_index() -> dict[Box, int]:
    gadgets, _, _, _, *_ = build_universe(3, cap=2)
    return {
        Box.from_coordinate_supports(3, gadget): index
        for index, gadget in enumerate(gadgets)
    }


@lru_cache(maxsize=1)
def naive_u3_fixture() -> U3Fixture:
    """Canonical clean all-positive weight-27 singleton presentation."""

    _, _, _, naive, *_ = build_universe(3, cap=2)
    indices = tuple(sorted(naive))
    decomposition = decomposition_from_indices(indices, ring=Z)
    return U3Fixture("naive-27", indices, decomposition)


def _embedded_strassen_terms() -> dict[int, dict[tuple[int, int], int]]:
    """Dictionary index -> ``(factor, n3-flat-entry) -> sign``."""

    source = strassen_decomposition(Z)
    index_by_box = _u3_box_index()
    output: dict[int, dict[tuple[int, int], int]] = {}
    for term in source.terms:
        coordinate_supports = []
        signs: dict[tuple[int, int], int] = {}
        for factor, vector in enumerate(term.factors):
            support = []
            for n2_flat, value in enumerate(vector):
                if value == 0:
                    continue
                row, column = divmod(n2_flat, 2)
                support.append((row, column))
                signs[(factor, row * 3 + column)] = int(value)
            coordinate_supports.append(tuple(support))
        box = Box.from_coordinate_supports(3, tuple(coordinate_supports))
        index = index_by_box[box]
        if index in output:
            raise ValueError("embedded Strassen fixture contains duplicate boxes")
        output[index] = signs
    if len(output) != 7:
        raise ValueError("embedded Strassen fixture does not contain seven terms")
    return output


@lru_cache(maxsize=1)
def block26_u3_fixture() -> U3Fixture:
    """Strassen on the 2x2x2 corner plus 19 positive singleton terms."""

    index_by_box = _u3_box_index()
    sign_maps = _embedded_strassen_terms()
    for i in range(3):
        for j in range(3):
            for k in range(3):
                if i < 2 and j < 2 and k < 2:
                    continue
                box = Box.from_coordinate_supports(3, (
                    ((i, j),), ((j, k),), ((i, k),),
                ))
                index = index_by_box[box]
                sign_maps[index] = {
                    (0, i * 3 + j): 1,
                    (1, j * 3 + k): 1,
                    (2, i * 3 + k): 1,
                }
    indices = tuple(sorted(sign_maps))
    if len(indices) != 26:
        raise ValueError("block-26 fixture has the wrong number of boxes")
    gadgets, _, _, _, *_ = build_universe(3, cap=2)
    flat_signs = []
    for index in indices:
        signs = sign_maps[index]
        for factor, support in enumerate(gadgets[index]):
            for row, column in sorted(support):
                try:
                    flat_signs.append(signs[(factor, row * 3 + column)])
                except KeyError as exc:
                    raise ValueError("block-26 coefficient/support drift") from exc
    decomposition = decomposition_from_indices(
        indices, ring=Z, entry_signs=tuple(flat_signs),
    )
    return U3Fixture("block-26", indices, decomposition)


@lru_cache(maxsize=1)
def u2_leader_indices() -> tuple[tuple[int, ...], ...]:
    """Map the four registered typed U2 leaders into the cap-two dictionary."""

    from intrinsic import gf2_tight_cover_leaders

    gadgets, _, _, _, *_ = build_universe(2, cap=2)
    index_by_box = {
        Box.from_coordinate_supports(2, gadget): index
        for index, gadget in enumerate(gadgets)
    }
    output = []
    for decomposition in gf2_tight_cover_leaders():
        indices = []
        for term in decomposition.terms:
            supports = []
            for vector in term.factors:
                supports.append(tuple(divmod(index, 2)
                                      for index, value in enumerate(vector) if value))
            indices.append(index_by_box[
                Box.from_coordinate_supports(2, tuple(supports))
            ])
        output.append(tuple(sorted(indices)))
    leaders = tuple(sorted(output))
    if len(leaders) != 4 or len(set(leaders)) != 4:
        raise ValueError("registered U2 leader fixture changed")
    return leaders


PARALLEL_MEET_U2_WORD = (8, 38, 55, 68, 388, 424, 542, 677, 891, 919)


@lru_cache(maxsize=1)
def parallel_meet_u2_fixture() -> SignedIncidenceSystem:
    return system_from_cap2_indices(2, PARALLEL_MEET_U2_WORD)


@lru_cache(maxsize=1)
def charged_leader_fixture() -> SignedIncidenceSystem:
    """Negative algebra control: toggle one demand in a clean U2 leader."""

    system = system_from_cap2_indices(2, u2_leader_indices()[0])
    cell = system.cells[0]
    return system.with_demand(cell, system.demand[0] ^ 1)


@lru_cache(maxsize=1)
def glued_rectangles_fixture() -> SignedIncidenceSystem:
    """Negative algebra control made from two pinned 1x2x2 rectangles.

    The boxes share one junk corner.  The other three corners of each box are
    pinned to zero, so rectangle flatness forces both shared occurrences to
    zero while junk cancellation demands their sum be one.
    """

    first = Box(3, ((0,), (0, 1), (0, 1)))
    second = Box(3, ((0,), (0, 2), (0, 2)))
    shared = Cell(0, 0, 0)
    goals = tuple(sorted((set(first.cells) | set(second.cells)) - {shared}))
    return build_signed_incidence(
        (first, second), goals,
        term_labels=("rectangle-0", "rectangle-1"),
    )


__all__ = [
    "PARALLEL_MEET_U2_WORD", "U3Fixture", "block26_u3_fixture",
    "charged_leader_fixture", "glued_rectangles_fixture", "naive_u3_fixture",
    "parallel_meet_u2_fixture", "u2_leader_indices",
]
