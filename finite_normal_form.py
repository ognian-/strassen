"""Exact declared-action normal forms for ``<2,2,2>`` over ``GF(2)``.

The scope is deliberately narrow.  Over ``GF(2)`` every nonzero scalar is
one, so rank-one term gauge is trivial.  Summand permutations are removed by
sorting the term rows, and the remaining declared Phase-1 action is exhausted
by the 216 elements of ``GL(2,2)^3`` and the six square factor symmetries.

Nothing in this module is a rational equivalence witness or a claim about the
full tensor stabilizer.  A cutoff computation is rejected rather than being
mislabelled as canonical.
"""

from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache
from itertools import product
from typing import Sequence

from brent import strassen_decomposition
from equivalence import SandwichWitness
from exact_linalg import BaseRing, determinant, matrix_vector_multiply
from intrinsic import gf2_tight_cover_leaders
from tensor_scheme import Decomposition, MatrixFormat, RankOneTerm


GF2 = BaseRing.prime_field(2)
FORMAT_222 = MatrixFormat(2, 2, 2)

GL2_2_ORDER = 6
LEGAL_FACTOR_SYMMETRY_ORDER = 6
DECLARED_FINITE_GROUP_ELEMENTS = GL2_2_ORDER ** 3 * LEGAL_FACTOR_SYMMETRY_ORDER
MAX_FINITE_NORMAL_FORM_SLOTS = 64
MAX_FINITE_NORMAL_FORM_WORK = (
    DECLARED_FINITE_GROUP_ELEMENTS * MAX_FINITE_NORMAL_FORM_SLOTS
)
DECLARED_ACTION_SCOPE = (
    "declared_generated_GL(2,2)^3_and_square_D6_with_trivial_GF2_term_gauge"
)


TermRow = tuple[int, int, int]
RowTable = tuple[TermRow, ...]


class FiniteNormalFormError(ValueError):
    """The requested finite normal form is unsupported or exceeds its bound."""


def finite_normal_form_preflight(
    matrix_format: MatrixFormat,
    ring: BaseRing,
    slot_count: int,
    *,
    group_element_cutoff: int | None = None,
) -> dict[str, object]:
    """Reject unsupported/cutoff requests before enumerating a group element."""

    if group_element_cutoff is not None:
        raise FiniteNormalFormError(
            "a cutoff orbit search is not a canonical normal form"
        )
    if not isinstance(matrix_format, MatrixFormat):
        raise FiniteNormalFormError("finite normal form requires a MatrixFormat")
    if not isinstance(ring, BaseRing):
        raise FiniteNormalFormError("finite normal form requires a BaseRing")
    if matrix_format != FORMAT_222:
        raise FiniteNormalFormError(
            "exact finite normal form supports only matrix format <2,2,2>"
        )
    if ring != GF2:
        raise FiniteNormalFormError(
            "exact finite normal form supports only GF(2); no rational witness is produced"
        )
    if (not isinstance(slot_count, int) or isinstance(slot_count, bool)
            or slot_count < 0):
        raise FiniteNormalFormError("finite normal-form slot count must be nonnegative")
    if slot_count > MAX_FINITE_NORMAL_FORM_SLOTS:
        raise FiniteNormalFormError(
            "finite normal-form slot count exceeds the hard library ceiling "
            f"{MAX_FINITE_NORMAL_FORM_SLOTS}"
        )
    work = DECLARED_FINITE_GROUP_ELEMENTS * slot_count
    if work > MAX_FINITE_NORMAL_FORM_WORK:
        raise FiniteNormalFormError(
            "finite normal-form work exceeds the hard library ceiling"
        )
    return {
        "matrix_format": matrix_format.to_json(),
        "coefficient_ring": ring.label,
        "slot_count": slot_count,
        "term_gauge_order": 1,
        "GL2_2_cubed_order": GL2_2_ORDER ** 3,
        "legal_factor_symmetry_order": LEGAL_FACTOR_SYMMETRY_ORDER,
        "group_elements": DECLARED_FINITE_GROUP_ELEMENTS,
        "modeled_term_actions": work,
        "modeled_term_action_ceiling": MAX_FINITE_NORMAL_FORM_WORK,
        "cutoff_used": False,
        "canonical": True,
    }


def _vector_mask(vector: Sequence[object]) -> int:
    if len(vector) != 4:
        raise FiniteNormalFormError("GF(2) normal-form factors must have dimension four")
    mask = 0
    for index, value in enumerate(vector):
        coerced = GF2.coerce(value)  # type: ignore[arg-type]
        if coerced:
            mask |= 1 << index
    return mask


def _mask_vector(mask: int) -> tuple[int, int, int, int]:
    if not isinstance(mask, int) or isinstance(mask, bool) or not 0 <= mask < 16:
        raise FiniteNormalFormError("a finite normal-form factor mask must lie in 0..15")
    return tuple((mask >> index) & 1 for index in range(4))  # type: ignore[return-value]


def _rows_from_decomposition(decomposition: Decomposition) -> RowTable:
    return tuple(sorted(
        tuple(_vector_mask(factor) for factor in term.factors)  # type: ignore[misc]
        for term in decomposition.terms
    ))


def _validate_rows(rows: Sequence[Sequence[int]], slot_count: int) -> RowTable:
    try:
        normalized = tuple(tuple(row) for row in rows)
    except TypeError as exc:
        raise FiniteNormalFormError("normal-form rows must be sequences") from exc
    if (len(normalized) != slot_count
            or any(len(row) != 3 for row in normalized)
            or any(not isinstance(mask, int) or isinstance(mask, bool)
                   or not 0 <= mask < 16 for row in normalized for mask in row)):
        raise FiniteNormalFormError("normal-form rows are malformed")
    typed: RowTable = normalized  # type: ignore[assignment]
    if tuple(sorted(typed)) != typed:
        raise FiniteNormalFormError("normal-form rows must be canonically sorted")
    return typed


def _decomposition_from_rows(rows: RowTable) -> Decomposition:
    space = FORMAT_222.tensor_space(GF2)
    return Decomposition(space, tuple(
        RankOneTerm(space, tuple(_mask_vector(mask) for mask in row))
        for row in rows
    ))


@lru_cache(maxsize=1)
def gl2_2_matrices() -> tuple[tuple[tuple[int, int], tuple[int, int]], ...]:
    """Return all six matrices of ``GL(2,2)`` in lexicographic order."""

    matrices = []
    for entries in product((0, 1), repeat=4):
        matrix = ((entries[0], entries[1]), (entries[2], entries[3]))
        if determinant(matrix, GF2) == GF2.one:
            matrices.append(matrix)
    result = tuple(matrices)
    if len(result) != GL2_2_ORDER:
        raise FiniteNormalFormError("GL(2,2) enumeration did not have order six")
    return result


def _mask_action(
    factor_map: Sequence[Sequence[object]],
) -> tuple[int, ...]:
    output = []
    for mask in range(16):
        vector = _mask_vector(mask)
        transformed = matrix_vector_multiply(factor_map, vector, GF2)  # type: ignore[arg-type]
        output.append(_vector_mask(transformed))
    return tuple(output)


@lru_cache(maxsize=1)
def _sandwich_mask_actions() -> tuple[
    tuple[tuple[int, ...], tuple[int, ...], tuple[int, ...]], ...
]:
    actions = []
    matrices = gl2_2_matrices()
    for P, Q, R in product(matrices, repeat=3):
        maps = SandwichWitness(FORMAT_222, GF2, P, Q, R).factor_maps()
        actions.append(tuple(_mask_action(factor_map) for factor_map in maps))
    result = tuple(actions)
    if len(result) != GL2_2_ORDER ** 3:
        raise FiniteNormalFormError("GL(2,2)^3 enumeration has the wrong size")
    return result  # type: ignore[return-value]


def _transpose_mask(mask: int) -> int:
    # Row-major 2x2 transpose swaps coordinates 1 and 2.
    return ((mask & 0b1001)
            | ((mask & 0b0010) << 1)
            | ((mask & 0b0100) >> 1))


def _cyclic_row(row: TermRow) -> TermRow:
    U, V, W = row
    return V, _transpose_mask(W), _transpose_mask(U)


def _reflection_row(row: TermRow) -> TermRow:
    U, V, W = row
    return W, _transpose_mask(V), U


def _factor_symmetry_row(row: TermRow, rotation: int, reflected: bool) -> TermRow:
    output = row
    for _ in range(rotation):
        output = _cyclic_row(output)
    return _reflection_row(output) if reflected else output


def _declared_orbit_from_rows(rows: RowTable) -> tuple[RowTable, ...]:
    orbit: set[RowTable] = set()
    for action in _sandwich_mask_actions():
        sandwiched = tuple(
            (action[0][row[0]], action[1][row[1]], action[2][row[2]])
            for row in rows
        )
        for rotation in range(3):
            for reflected in (False, True):
                orbit.add(tuple(sorted(
                    _factor_symmetry_row(row, rotation, reflected)
                    for row in sandwiched
                )))
    return tuple(sorted(orbit))


def declared_orbit_rows(
    decomposition: Decomposition,
    matrix_format: MatrixFormat = FORMAT_222,
    *,
    group_element_cutoff: int | None = None,
) -> tuple[RowTable, ...]:
    """Enumerate the exact row-sorted orbit under the declared finite action."""

    if not isinstance(decomposition, Decomposition):
        raise FiniteNormalFormError("finite orbit enumeration requires a Decomposition")
    finite_normal_form_preflight(
        matrix_format, decomposition.space.ring, decomposition.slot_count,
        group_element_cutoff=group_element_cutoff,
    )
    if decomposition.space != matrix_format.tensor_space(decomposition.space.ring):
        raise FiniteNormalFormError("decomposition does not match the matrix format")
    return _declared_orbit_from_rows(_rows_from_decomposition(decomposition))


@dataclass(frozen=True)
class FiniteNormalFormCertificate:
    source: Decomposition
    matrix_format: MatrixFormat
    canonical_decomposition: Decomposition
    canonical_rows: RowTable
    orbit_size: int
    group_elements_enumerated: int

    def __post_init__(self) -> None:
        if not isinstance(self.source, Decomposition):
            raise FiniteNormalFormError("normal-form certificate requires a source")
        if (not isinstance(self.orbit_size, int) or isinstance(self.orbit_size, bool)
                or self.orbit_size < 1
                or not isinstance(self.group_elements_enumerated, int)
                or isinstance(self.group_elements_enumerated, bool)
                or self.group_elements_enumerated < 1):
            raise FiniteNormalFormError(
                "normal-form orbit/group counts must be positive non-boolean integers"
            )
        policy = finite_normal_form_preflight(
            self.matrix_format, self.source.space.ring, self.source.slot_count
        )
        if self.source.space != self.matrix_format.tensor_space(GF2):
            raise FiniteNormalFormError("normal-form source has the wrong ambient type")
        rows = _validate_rows(self.canonical_rows, self.source.slot_count)
        if (not isinstance(self.canonical_decomposition, Decomposition)
                or self.canonical_decomposition.space != self.source.space
                or _rows_from_decomposition(self.canonical_decomposition) != rows):
            raise FiniteNormalFormError(
                "canonical decomposition disagrees with the canonical rows"
            )
        orbit = _declared_orbit_from_rows(_rows_from_decomposition(self.source))
        if not orbit or rows != orbit[0] or self.orbit_size != len(orbit):
            raise FiniteNormalFormError("normal-form certificate is not the exact orbit minimum")
        if self.group_elements_enumerated != policy["group_elements"]:
            raise FiniteNormalFormError("normal-form certificate has an incomplete group count")
        object.__setattr__(self, "canonical_rows", rows)

    @property
    def action_scope(self) -> str:
        return DECLARED_ACTION_SCOPE

    @property
    def canonical(self) -> bool:
        return True

    @property
    def rational_equivalence_witness(self) -> bool:
        return False

    def to_data(self) -> dict[str, object]:
        return {
            "kind": "exact_finite_declared_action_normal_form",
            "matrix_format": self.matrix_format.to_json(),
            "coefficient_ring": GF2.label,
            "action_scope": self.action_scope,
            "full_tensor_stabilizer_claimed": False,
            "rational_equivalence_witness": False,
            "term_gauge": "trivial because GF(2)^*={1}",
            "summand_permutation": "canonical lexicographic row sort",
            "canonical": True,
            "cutoff_used": False,
            "group_elements_enumerated": self.group_elements_enumerated,
            "orbit_size": self.orbit_size,
            "canonical_rows_factor_bitmasks": [list(row) for row in self.canonical_rows],
            "resource_policy": finite_normal_form_preflight(
                self.matrix_format, GF2, self.source.slot_count
            ),
            "research_boundaries": [
                "rational normal forms OPEN",
                "full tensor-stabilizer equality not claimed",
            ],
        }


def finite_normal_form(
    decomposition: Decomposition,
    matrix_format: MatrixFormat = FORMAT_222,
    *,
    group_element_cutoff: int | None = None,
) -> FiniteNormalFormCertificate:
    """Return the exact orbit minimum; cutoff requests are always rejected."""

    orbit = declared_orbit_rows(
        decomposition, matrix_format,
        group_element_cutoff=group_element_cutoff,
    )
    if not orbit:
        raise FiniteNormalFormError("declared finite orbit unexpectedly empty")
    canonical_rows = orbit[0]
    return FiniteNormalFormCertificate(
        decomposition,
        matrix_format,
        _decomposition_from_rows(canonical_rows),
        canonical_rows,
        len(orbit),
        DECLARED_FINITE_GROUP_ELEMENTS,
    )


def _in_cap2_chart(rows: RowTable) -> bool:
    return all(0 < mask.bit_count() <= 2 for row in rows for mask in row)


@dataclass(frozen=True)
class StrassenCap2IntersectionReport:
    orbit_rows: tuple[RowTable, ...]
    cap2_rows: tuple[RowTable, ...]
    registered_leader_rows: tuple[RowTable, ...]

    def __post_init__(self) -> None:
        exact_orbit = declared_orbit_rows(strassen_decomposition(GF2), FORMAT_222)
        try:
            orbit = tuple(self.orbit_rows)
            cap2 = tuple(self.cap2_rows)
            leaders = tuple(self.registered_leader_rows)
        except TypeError as exc:
            raise FiniteNormalFormError(
                "Strassen cap-2 report fields must be sequences"
            ) from exc
        expected_cap2 = tuple(row for row in exact_orbit if _in_cap2_chart(row))
        expected_leaders = tuple(sorted(
            _rows_from_decomposition(leader) for leader in gf2_tight_cover_leaders()
        ))
        if orbit != exact_orbit:
            raise FiniteNormalFormError("Strassen orbit report is not exhaustive")
        if cap2 != expected_cap2:
            raise FiniteNormalFormError("cap-2 intersection report is incorrect")
        if leaders != expected_leaders:
            raise FiniteNormalFormError("registered leader rows are incorrect")
        if set(cap2) != set(leaders):
            raise FiniteNormalFormError(
                "declared-action cap-2 intersection does not equal the four leaders"
            )
        object.__setattr__(self, "orbit_rows", orbit)
        object.__setattr__(self, "cap2_rows", cap2)
        object.__setattr__(self, "registered_leader_rows", leaders)

    def to_data(self) -> dict[str, object]:
        return {
            "kind": "declared_action_Strassen_orbit_cap2_intersection",
            "coefficient_ring": GF2.label,
            "matrix_format": FORMAT_222.to_json(),
            "action_scope": DECLARED_ACTION_SCOPE,
            "orbit_size": len(self.orbit_rows),
            "cap2_intersection_size": len(self.cap2_rows),
            "registered_leader_count": len(self.registered_leader_rows),
            "cap2_intersection_equals_registered_leaders":
                self.cap2_rows == self.registered_leader_rows,
            "full_tensor_stabilizer_claimed": False,
            "rational_equivalence_witness": False,
            "cap2_scope": "every displayed factor has support size one or two",
        }


def strassen_cap2_orbit_intersection() -> StrassenCap2IntersectionReport:
    orbit = declared_orbit_rows(strassen_decomposition(GF2), FORMAT_222)
    cap2 = tuple(rows for rows in orbit if _in_cap2_chart(rows))
    leaders = tuple(sorted(
        _rows_from_decomposition(leader) for leader in gf2_tight_cover_leaders()
    ))
    return StrassenCap2IntersectionReport(orbit, cap2, leaders)


__all__ = [
    "DECLARED_ACTION_SCOPE", "DECLARED_FINITE_GROUP_ELEMENTS", "FORMAT_222",
    "FiniteNormalFormCertificate", "FiniteNormalFormError", "GF2",
    "MAX_FINITE_NORMAL_FORM_SLOTS", "MAX_FINITE_NORMAL_FORM_WORK",
    "StrassenCap2IntersectionReport", "declared_orbit_rows",
    "finite_normal_form", "finite_normal_form_preflight", "gl2_2_matrices",
    "strassen_cap2_orbit_intersection",
]
