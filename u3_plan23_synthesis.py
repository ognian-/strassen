"""Target-constrained weight-three signing synthesis for Plan 23.

This module deliberately enumerates only certified embedded-U2 atoms of
local weight three which are incident to one of the seven literal Plan-23
holes.  It does not enumerate weight-four atoms, compose two new atoms, or
claim anything about the native U3 kernel.

The public compiler is layered over small, independently testable helpers:

* ``target_support_schedule`` builds the complete cut/corner/atom schedule;
* ``affine_signing_classes`` enumerates every unit signing modulo whole
  reversal from the literal GF(2) equations; and
* ``classify_endpoint`` keeps full-factor, gauge, TermKey and support
  incidence separate.

The strict Plan-23 records are imported lazily in the compiler so that these
mathematical helpers remain usable by the independent checker without
depending on the producer's serialization layer.
"""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from functools import lru_cache
from typing import Iterable, Mapping, Sequence

from exact_linalg import Z
from gadget_universe import build_universe
from plan14_records import SparseEntries, add_sparse, negate_sparse
from plan15_records import relation_key
from plan17_records import TermWitness
from tensor_scheme import MatrixFormat, RankOneTerm
from transition_presentation import load_primary_atoms
from u3_anchor import BASE_CORNER
from u3_branch import stable_digest
from u3_moves import U2_ATOM_COUNT, U2_WEIGHT3_COUNT, corner_embedding, corners
from u3_plan14_atoms import ExactPresentationTerm
from u3_plan18_cover import witness_from_rank_one
from u3_plan21_grammar import witness_class


MAX_SUPPORT_ROWS = 24_000
MAX_RETAINED_INCIDENT_SUPPORTS = 2_000
MAX_SIGNING_CANDIDATES = 250_000
MATCH_DISPOSITIONS = {
    "exact_full_witness",
    "gauge_equivalent",
    "termkey_only",
    "support_only",
    "no_incidence",
}


class Plan23SynthesisError(ValueError):
    """The target signing shell or one of its exact witnesses is malformed."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise Plan23SynthesisError(message)


def _valid_id(value: object) -> bool:
    return (
        type(value) is str and len(value) == 64
        and all(character in "0123456789abcdef" for character in value)
    )


def overlap_word(
    corner: tuple[tuple[int, int], tuple[int, int], tuple[int, int]],
) -> str:
    """Namespace an embedded corner by its coordinate overlap with ``c0``."""

    _require(corner in corners(), "target shell contains an unknown U2 corner")
    return "".join(
        "2" if axis == base else "1"
        for axis, base in zip(corner, BASE_CORNER, strict=True)
    )


@dataclass(frozen=True, slots=True)
class TargetSupportRow:
    """One deterministic cut/corner/local-atom support query."""

    cut_id: str
    target_witness: TermWitness
    target_witness_class_id: str
    corner: tuple[tuple[int, int], tuple[int, int], tuple[int, int]]
    corner_ordinal: int
    corner_overlap_word: str
    local_atom_index: int
    support_columns: tuple[int, int, int]
    target_support_incident: bool
    row_id: str

    def __post_init__(self) -> None:
        payload = self._payload()
        _require(
            _valid_id(self.cut_id)
            and type(self.target_witness) is TermWitness
            and _valid_id(self.target_witness_class_id)
            and self.target_witness_class_id
            == _full_class_id(self.target_witness)
            and self.corner in corners()
            and self.corner_ordinal == corners().index(self.corner)
            and self.corner_overlap_word == overlap_word(self.corner)
            and type(self.local_atom_index) is int
            and 0 <= self.local_atom_index < U2_WEIGHT3_COUNT
            and self.support_columns
            == tuple(sorted(set(self.support_columns)))
            and len(self.support_columns) == 3
            and self.target_support_incident
            == (self.target_witness.column in self.support_columns)
            and _valid_id(self.row_id)
            and self.row_id == stable_digest(payload),
            "target support row is malformed",
        )

    @classmethod
    def create(
        cls, *, cut_id: str, target_witness: TermWitness,
        corner: tuple[tuple[int, int], tuple[int, int], tuple[int, int]],
        local_atom_index: int, support_columns: Sequence[int],
    ) -> "TargetSupportRow":
        columns = tuple(sorted(set(int(value) for value in support_columns)))
        corner_ordinal = corners().index(corner)
        class_id = _full_class_id(target_witness)
        payload = {
            "schema": "plan23_target_support_row_v1",
            "cut_id": cut_id,
            "target_witness_class_id": class_id,
            "corner": [list(pair) for pair in corner],
            "corner_ordinal": corner_ordinal,
            "corner_overlap_word": overlap_word(corner),
            "local_atom_index": local_atom_index,
            "support_columns": list(columns),
            "target_support_incident": target_witness.column in columns,
        }
        return cls(
            cut_id, target_witness, class_id, corner, corner_ordinal,
            overlap_word(corner), local_atom_index, columns,
            target_witness.column in columns, stable_digest(payload),
        )

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan23_target_support_row_v1",
            "cut_id": self.cut_id,
            "target_witness_class_id": self.target_witness_class_id,
            "corner": [list(pair) for pair in self.corner],
            "corner_ordinal": self.corner_ordinal,
            "corner_overlap_word": self.corner_overlap_word,
            "local_atom_index": self.local_atom_index,
            "support_columns": list(self.support_columns),
            "target_support_incident": self.target_support_incident,
        }

    def to_data(self) -> dict[str, object]:
        return {**self._payload(), "row_id": self.row_id}


@dataclass(frozen=True, slots=True)
class AffineSigningClass:
    """One exact local signing class, modulo reversal but with full factors."""

    local_atom_index: int
    signing_ordinal: int
    representative_solution: int
    raw_solution_count: int
    variable_count: int
    equation_rank: int
    terms: tuple[
        ExactPresentationTerm, ExactPresentationTerm, ExactPresentationTerm
    ]
    class_id: str

    def __post_init__(self) -> None:
        _require(
            0 <= self.local_atom_index < U2_WEIGHT3_COUNT
            and self.signing_ordinal >= 0
            and self.representative_solution >= 0
            and self.raw_solution_count == 2
            and 0 <= self.equation_rank < self.variable_count
            and type(self.terms) is tuple and len(self.terms) == 3
            and not add_sparse(*(row.signed_entries for row in self.terms))
            and _valid_id(self.class_id),
            "affine signing class is malformed",
        )


@dataclass(frozen=True, slots=True)
class SynthesisNotRun:
    """Typed Phase-2 stop when no suffix-compatible hole requests Phase 4."""

    cut_atlas_id: str
    contract_atlas_id: str
    considered_cut_ids: tuple[str, ...]
    status: str
    reason: str
    result_id: str

    def __post_init__(self) -> None:
        _require(
            _valid_id(self.cut_atlas_id)
            and _valid_id(self.contract_atlas_id)
            and self.considered_cut_ids
            == tuple(sorted(set(self.considered_cut_ids)))
            and self.considered_cut_ids
            and all(_valid_id(row) for row in self.considered_cut_ids)
            and self.status == "not_run_no_suffix_compatible_cut"
            and self.reason == "phase2_found_no_compatible_hole_contract"
            and _valid_id(self.result_id)
            and self.result_id == stable_digest(self._payload()),
            "no-synthesis result lost its exact Phase-2 stop binding",
        )

    @classmethod
    def create(
        cls, *, cut_atlas_id: str, contract_atlas_id: str,
        considered_cut_ids: Sequence[str],
    ) -> "SynthesisNotRun":
        row = object.__new__(cls)
        object.__setattr__(row, "cut_atlas_id", cut_atlas_id)
        object.__setattr__(row, "contract_atlas_id", contract_atlas_id)
        object.__setattr__(
            row, "considered_cut_ids", tuple(sorted(set(considered_cut_ids))),
        )
        object.__setattr__(
            row, "status", "not_run_no_suffix_compatible_cut",
        )
        object.__setattr__(
            row, "reason", "phase2_found_no_compatible_hole_contract",
        )
        object.__setattr__(row, "result_id", stable_digest(row._payload()))
        row.__post_init__()
        return row

    @property
    def complete(self) -> bool:
        return True

    @property
    def shells(self) -> tuple[object, ...]:
        return ()

    @property
    def incidences(self) -> tuple[object, ...]:
        return ()

    @property
    def candidates(self) -> tuple[object, ...]:
        return ()

    @property
    def constructors(self) -> tuple[object, ...]:
        return ()

    @property
    def disposition_counts(self) -> tuple[tuple[str, int], ...]:
        return tuple((name, 0) for name in sorted(MATCH_DISPOSITIONS))

    @property
    def selected_candidate_ids(self) -> tuple[str, ...]:
        return ()

    @property
    def cursor(self) -> None:
        return None

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan23_synthesis_not_run_v1",
            "cut_atlas_id": self.cut_atlas_id,
            "contract_atlas_id": self.contract_atlas_id,
            "considered_cut_ids": list(self.considered_cut_ids),
            "status": self.status,
            "reason": self.reason,
        }

    def to_data(self, *, include_rows: bool = True) -> dict[str, object]:
        del include_rows
        return {
            **self._payload(),
            "complete": True,
            "shells": [],
            "incidences": [],
            "disposition_counts": [list(row)
                                   for row in self.disposition_counts],
            "selected_candidate_ids": [],
            "cursor": None,
            "result_id": self.result_id,
        }


def _full_class_id(witness: TermWitness) -> str:
    # Importing this tiny record helper is safe: it hashes a class payload and
    # does not perform Plan-22 search or grouping.
    from plan22_records import full_witness_class_id

    return full_witness_class_id(witness)


@lru_cache(maxsize=1)
def _u2_data() -> tuple[tuple[tuple[int, ...], ...], tuple[object, ...]]:
    atoms = tuple(load_primary_atoms()[:U2_WEIGHT3_COUNT])
    gadgets, *_ = build_universe(2, cap=2)
    _require(len(atoms) == U2_WEIGHT3_COUNT,
             "certified local weight-three atom table changed")
    return atoms, tuple(gadgets)


def _atom_sign_system(
    atom: tuple[int, ...], gadgets: Sequence[object],
) -> tuple[tuple[tuple[int, int], ...], tuple[tuple[object, ...], ...], int]:
    """Build the literal affine sign equations without Plan-15 helpers."""

    variable_map: dict[tuple[int, object, object], int] = {}
    descriptors: list[tuple[object, ...]] = []
    for slot, gadget_index in enumerate(atom):
        variable_map[(slot, "overall", None)] = len(descriptors)
        descriptors.append(("overall", slot, None))
        gadget = gadgets[gadget_index]
        for factor, side in enumerate(gadget):  # type: ignore[union-attr]
            for coordinate in sorted(side)[1:]:
                variable_map[(slot, factor, coordinate)] = len(descriptors)
                descriptors.append((factor, slot, coordinate))
    variable_count = len(descriptors)
    _require(variable_count <= 16,
             "target-constrained signing exceeds the declared local cap")
    incidence: dict[tuple[object, ...], list[int]] = {}
    for slot, gadget_index in enumerate(atom):
        gadget = gadgets[gadget_index]
        for a in sorted(gadget[0]):  # type: ignore[index]
            for b in sorted(gadget[1]):  # type: ignore[index]
                for c in sorted(gadget[2]):  # type: ignore[index]
                    row = 1 << variable_map[(slot, "overall", None)]
                    cell = (a, b, c)
                    for factor, coordinate in enumerate(cell):
                        key = (slot, factor, coordinate)
                        if key in variable_map:
                            row ^= 1 << variable_map[key]
                    incidence.setdefault(cell, []).append(row)
    _require(
        incidence and all(len(rows) == 2 for rows in incidence.values()),
        "local weight-three atom lost its pairwise cancellation incidence",
    )
    equations = tuple((rows[0] ^ rows[1], 1)
                      for _, rows in sorted(incidence.items()))
    return equations, tuple(descriptors), variable_count


def _gf2_rank(equations: Sequence[tuple[int, int]]) -> int:
    basis: dict[int, int] = {}
    for supplied, _ in equations:
        row = supplied
        while row:
            pivot = row.bit_length() - 1
            old = basis.get(pivot)
            if old is None:
                basis[pivot] = row
                break
            row ^= old
    return len(basis)


def _solutions(
    equations: Sequence[tuple[int, int]], variable_count: int,
) -> tuple[int, ...]:
    output = tuple(
        value for value in range(1 << variable_count)
        if all(((row & value).bit_count() & 1) == rhs
               for row, rhs in equations)
    )
    _require(output, "target-constrained affine sign system is inconsistent")
    return output


def _map_local_coordinate(
    factor: int, coordinate: tuple[int, int],
    corner: tuple[tuple[int, int], tuple[int, int], tuple[int, int]],
) -> tuple[int, int]:
    i_values, j_values, k_values = corner
    if factor == 0:
        return i_values[coordinate[0]], j_values[coordinate[1]]
    if factor == 1:
        return j_values[coordinate[0]], k_values[coordinate[1]]
    _require(factor == 2, "local signing has an unknown tensor factor")
    return i_values[coordinate[0]], k_values[coordinate[1]]


def _terms_for_solution(
    atom: tuple[int, ...], gadgets: Sequence[object],
    descriptors: Sequence[tuple[object, ...]], solution: int,
    corner: tuple[tuple[int, int], tuple[int, int], tuple[int, int]],
) -> tuple[ExactPresentationTerm, ExactPresentationTerm,
           ExactPresentationTerm]:
    embedding = corner_embedding(corner)
    descriptor_index = {
        tuple(descriptor): index
        for index, descriptor in enumerate(descriptors)
    }
    terms = []
    for slot, local_column in enumerate(atom):
        gadget = gadgets[local_column]
        overall = descriptor_index[("overall", slot, None)]
        coefficient = -1 if ((solution >> overall) & 1) else 1
        factors = [[0] * 9 for _ in range(3)]
        for factor, side in enumerate(gadget):  # type: ignore[union-attr]
            ordered = tuple(sorted(side))
            for ordinal, coordinate in enumerate(ordered):
                sign = 1
                if ordinal:
                    variable = descriptor_index[(factor, slot, coordinate)]
                    sign = -1 if ((solution >> variable) & 1) else 1
                row, column = _map_local_coordinate(
                    factor, coordinate, corner,
                )
                factors[factor][3 * row + column] = sign
        terms.append(ExactPresentationTerm.from_factors(
            coefficient, embedding[local_column], factors,
        ))
    result = tuple(sorted(terms, key=lambda row: row.canonical_key))
    _require(
        len(result) == 3
        and not add_sparse(*(row.signed_entries for row in result)),
        "affine solution did not embed as an exact U3 zero relation",
    )
    return result  # type: ignore[return-value]


@lru_cache(maxsize=8_192)
def affine_signing_classes(
    local_atom_index: int,
    corner: tuple[tuple[int, int], tuple[int, int], tuple[int, int]],
) -> tuple[AffineSigningClass, ...]:
    """Enumerate all integral-unit signings modulo whole reversal."""

    _require(
        type(local_atom_index) is int
        and 0 <= local_atom_index < U2_WEIGHT3_COUNT
        and corner in corners(),
        "signing query is outside the target weight-three shell",
    )
    atoms, gadgets = _u2_data()
    atom = atoms[local_atom_index]
    equations, descriptors, variable_count = _atom_sign_system(atom, gadgets)
    rank = _gf2_rank(equations)
    raw_solutions = _solutions(equations, variable_count)
    by_key: dict[
        tuple[SparseEntries, ...],
        tuple[int, tuple[ExactPresentationTerm, ...]],
    ] = {}
    raw_key_counts: Counter[tuple[SparseEntries, ...]] = Counter()
    for solution in raw_solutions:
        terms = _terms_for_solution(
            atom, gadgets, descriptors, solution, corner,
        )
        key = relation_key(terms, modulo_reversal=True)
        raw_key_counts[key] += 1
        old = by_key.setdefault(key, (solution, terms))
        if solution < old[0]:
            by_key[key] = (solution, terms)
    _require(
        all(count == 2 for count in raw_key_counts.values())
        and len(by_key) * 2 == len(raw_solutions)
        and len(by_key) == 1 << (variable_count - rank - 1),
        "whole reversal did not pair the complete affine signing fibre",
    )
    output = []
    for ordinal, (key, (solution, supplied)) in enumerate(sorted(by_key.items())):
        terms = tuple(supplied)
        payload = {
            "schema": "plan23_affine_weight3_signing_class_v1",
            "local_atom_index": local_atom_index,
            "corner": [list(pair) for pair in corner],
            "relation_modulo_reversal": [
                [list(item) for item in entries] for entries in key
            ],
        }
        output.append(AffineSigningClass(
            local_atom_index, ordinal, solution, 2, variable_count, rank,
            terms, stable_digest(payload),
        ))
    return tuple(output)


@lru_cache(maxsize=32_768)
def _presentation_witness(term: ExactPresentationTerm) -> TermWitness:
    space = MatrixFormat(3, 3, 3).tensor_space(Z)
    witness = witness_from_rank_one(
        term.column_index, RankOneTerm(space, term.factors),
    )
    _require(witness.entries == term.unsigned_entries,
             "presentation endpoint changed during witness reconstruction")
    return witness


def classify_endpoint(
    target: TermWitness, candidate: TermWitness | None,
) -> str:
    """Classify one endpoint without allowing lossy identity promotion."""

    _require(type(target) is TermWitness,
             "target incidence needs a literal missing witness")
    if candidate is None or candidate.column != target.column:
        return "no_incidence"
    _require(type(candidate) is TermWitness,
             "candidate incidence needs a literal factor witness")
    if candidate.term_key != target.term_key:
        return "support_only"
    if candidate == target:
        return "exact_full_witness"
    if witness_class(candidate) == witness_class(target):
        return "gauge_equivalent"
    return "termkey_only"


def _normal_corner(value: object) -> tuple[
    tuple[int, int], tuple[int, int], tuple[int, int]
]:
    corner = tuple(tuple(int(item) for item in pair) for pair in value)  # type: ignore[arg-type]
    _require(corner in corners(), "cut supplied an unknown supporting corner")
    return corner  # type: ignore[return-value]


def _cut_rows(cuts: Iterable[object]) -> tuple[object, ...]:
    result = tuple(sorted(tuple(cuts), key=lambda row: getattr(row, "cut_id", "")))
    _require(
        result and len({getattr(row, "cut_id", None) for row in result})
        == len(result)
        and all(_valid_id(getattr(row, "cut_id", None))
                and type(getattr(row, "missing_witness", None)) is TermWitness
                for row in result),
        "target synthesis cuts are empty, duplicated, or unresolved",
    )
    return result


def target_support_schedule(cuts: Iterable[object]) -> tuple[TargetSupportRow, ...]:
    """Build every cut/corner/weight-three support query before filtering."""

    atoms, _ = _u2_data()
    rows = []
    for cut in _cut_rows(cuts):
        witness = getattr(cut, "missing_witness")
        supplied_corners = tuple(
            sorted({_normal_corner(value)
                    for value in getattr(cut, "supporting_corners", ())})
        )
        _require(supplied_corners,
                 "one target cut has no literal supporting corner")
        for corner in supplied_corners:
            embedding = corner_embedding(corner)
            _require(witness.column in set(embedding),
                     "declared supporting corner omits the target support")
            for atom_index, atom in enumerate(atoms):
                columns = tuple(sorted(embedding[value] for value in atom))
                rows.append(TargetSupportRow.create(
                    cut_id=getattr(cut, "cut_id"),
                    target_witness=witness,
                    corner=corner,
                    local_atom_index=atom_index,
                    support_columns=columns,
                ))
    result = tuple(sorted(rows, key=lambda row: (
        row.cut_id, row.corner_ordinal, row.local_atom_index,
    )))
    _require(
        len({row.row_id for row in result}) == len(result),
        "target support schedule contains a duplicate work row",
    )
    return result


@lru_cache(maxsize=1)
def _local_target_incidence_counts() -> tuple[
    tuple[int, ...], tuple[int, ...]
]:
    """Count support incidence in both certified local weight layers."""

    atoms = tuple(load_primary_atoms())
    _require(len(atoms) == U2_ATOM_COUNT,
             "certified local weight-three/four table changed")
    weight3 = [0] * 1_000
    weight4 = [0] * 1_000
    for atom_index, atom in enumerate(atoms):
        bucket = weight3 if atom_index < U2_WEIGHT3_COUNT else weight4
        for column in atom:
            bucket[column] += 1
    return tuple(weight3), tuple(weight4)


def target_incidence_sizing(cuts: Iterable[object]) -> dict[str, object]:
    """Cheaply size weight 3 and 4 before selecting the active shell.

    This pass visits support sets only.  It neither solves signs nor promotes
    a weight-four relation into Plan 23's active alphabet.
    """

    weight3, weight4 = _local_target_incidence_counts()
    rows = []
    for cut in _cut_rows(cuts):
        witness = getattr(cut, "missing_witness")
        for corner in tuple(sorted({
            _normal_corner(value)
            for value in getattr(cut, "supporting_corners", ())
        })):
            embedding = corner_embedding(corner)
            _require(witness.column in embedding,
                     "sizing corner omits its demanded support")
            local_column = embedding.index(witness.column)
            rows.append({
                "cut_id": getattr(cut, "cut_id"),
                "missing_witness_class_id": _full_class_id(witness),
                "corner": [list(pair) for pair in corner],
                "overlap_word": overlap_word(corner),
                "local_column": local_column,
                "weight3_support_incidence_count": weight3[local_column],
                "weight4_support_incidence_count": weight4[local_column],
            })
    rows.sort(key=lambda row: (
        str(row["cut_id"]), str(row["overlap_word"]), row["corner"],
    ))
    _require(rows and all(
        int(row["weight3_support_incidence_count"]) > 0
        or int(row["weight4_support_incidence_count"]) > 0
        for row in rows
    ), "a demanded support has no certified local incidence")
    payload = {
        "schema": "plan23_target_incidence_sizing_v1",
        "weight3_atom_count": U2_WEIGHT3_COUNT,
        "weight4_atom_count": U2_ATOM_COUNT - U2_WEIGHT3_COUNT,
        "rows": rows,
        "generation_performed": False,
    }
    return {**payload, "sizing_sha256": stable_digest(payload)}


def _oriented_terms(
    signing: AffineSigningClass, orientation: int,
) -> tuple[ExactPresentationTerm, ExactPresentationTerm,
           ExactPresentationTerm]:
    _require(orientation in (-1, 1),
             "operational relation orientation must be plus or minus one")
    return tuple(sorted((
        row if orientation == 1
        else row.with_presentation_sign(-row.presentation_sign)
        for row in signing.terms
    ), key=lambda row: row.canonical_key))  # type: ignore[return-value]


def _sides(
    terms: Sequence[ExactPresentationTerm],
) -> tuple[tuple[TermWitness, ...], tuple[TermWitness, ...]]:
    required = tuple(sorted(
        (_presentation_witness(row) for row in terms
         if row.presentation_sign == -1),
        key=lambda row: (row.term_key, _full_class_id(row), row.term_sha256),
    ))
    produced = tuple(sorted(
        (_presentation_witness(row) for row in terms
         if row.presentation_sign == 1),
        key=lambda row: (row.term_key, _full_class_id(row), row.term_sha256),
    ))
    _require(required and produced and len(required) + len(produced) == 3,
             "oriented zero relation has an empty or malformed side")
    return required, produced


def _source_disposition(
    required: Sequence[TermWitness], source_bindings: Sequence[object],
) -> tuple[tuple[object, ...], tuple[TermWitness, ...]]:
    source_terms = tuple(getattr(row, "witness") for row in source_bindings)
    present = []
    missing = []
    for wanted in required:
        exact = tuple(row for row in source_terms if row == wanted)
        gauge = tuple(
            row for row in source_terms
            if row.term_key == wanted.term_key
            and witness_class(row) == witness_class(wanted)
        )
        if exact:
            chosen = min(exact, key=lambda row: row.term_sha256)
            present.append(next(row for row in source_bindings
                                if getattr(row, "witness") == chosen))
        elif gauge:
            chosen = min(gauge, key=lambda row: row.term_sha256)
            present.append(next(row for row in source_bindings
                                if getattr(row, "witness") == chosen))
        else:
            missing.append(wanted)
    key = lambda row: (row.term_key, _full_class_id(row), row.term_sha256)
    return (
        tuple(sorted(present, key=lambda row: key(getattr(row, "witness")))),
        tuple(sorted(missing, key=key)),
    )


def _source_terms_from_atlas(atlas: object) -> tuple[TermWitness, ...]:
    direct = getattr(atlas, "source_terms", None)
    if direct is not None:
        rows = tuple(direct)
    else:
        state = getattr(atlas, "source_state", None)
        view = getattr(state, "view", state)
        tagged = tuple(getattr(view, "terms", ()))
        rows = tuple(getattr(row, "witness", row) for row in tagged)
    _require(rows and all(type(row) is TermWitness for row in rows),
             "cut atlas has no literal source witness population")
    return rows


def _source_bindings_from_atlas(atlas: object) -> tuple[object, ...]:
    rows = tuple(getattr(atlas, "source_owner_bindings", ()))
    _require(
        rows and all(type(getattr(row, "witness", None)) is TermWitness
                     and tuple(getattr(row, "owners", ()))
                     and type(getattr(row, "origin", None)) is str
                     for row in rows),
        "cut atlas has no complete source owner binding population",
    )
    return rows


def _atlas_id(atlas: object) -> str:
    for name in ("cut_atlas_id", "atlas_id", "star_id"):
        value = getattr(atlas, name, None)
        if _valid_id(value):
            return value
    raise Plan23SynthesisError("cut atlas has no stable upstream identity")


def _contract_atlas_id(atlas: object) -> str:
    for name in ("contract_atlas_id", "atlas_id", "result_id"):
        value = getattr(atlas, name, None)
        if _valid_id(value):
            return value
    rows = tuple(getattr(atlas, "contracts", ()))
    _require(rows, "contract atlas has neither rows nor stable identity")
    return stable_digest({
        "schema": "plan23_synthesis_contract_binding_v1",
        "contracts": sorted((
            str(getattr(row, "contract_id", "")),
            str(getattr(row, "cut_id", "")),
            bool(getattr(row, "suffix_compatible", False)),
        ) for row in rows),
    })


def _candidate_payload(
    row: TargetSupportRow, signing: AffineSigningClass, orientation: int,
    required: Sequence[TermWitness], produced: Sequence[TermWitness],
    disposition: str,
) -> dict[str, object]:
    return {
        "schema": "plan23_target_atom_candidate_v1",
        "cut_id": row.cut_id,
        "target_witness_class_id": row.target_witness_class_id,
        "corner": [list(pair) for pair in row.corner],
        "corner_ordinal": row.corner_ordinal,
        "overlap_word": row.corner_overlap_word,
        "local_atom_index": row.local_atom_index,
        "support_columns": list(row.support_columns),
        "signing_class_id": signing.class_id,
        "signing_ordinal": signing.signing_ordinal,
        "orientation": orientation,
        "required_witness_class_ids": [_full_class_id(item) for item in required],
        "produced_witness_class_ids": [_full_class_id(item) for item in produced],
        "match_disposition": disposition,
    }


def compile_synthesis_shell(
    cut_atlas: object | None = None, contract_atlas: object | None = None, *,
    cuts: Sequence[object] | None = None,
    eligible_cut_ids: Sequence[str] | None = None,
    maximum_support_rows: int = MAX_SUPPORT_ROWS,
    maximum_retained_supports: int = MAX_RETAINED_INCIDENT_SUPPORTS,
    maximum_signing_candidates: int = MAX_SIGNING_CANDIDATES,
    cursor: object | None = None,
) -> object:
    """Compile the bounded target-incident weight-three shell.

    Strict record construction is intentionally kept in this outer adapter;
    the mathematical enumeration above has no dependency on Plan-23 producer
    records and can therefore be reused by the independent checker.
    """

    if cut_atlas is None:
        from u3_plan23_cuts import compile_cut_atlas

        cut_atlas = compile_cut_atlas()
    atlas_cuts = _cut_rows(getattr(cut_atlas, "cuts"))
    atlas_by_id = {getattr(row, "cut_id"): row for row in atlas_cuts}
    atlas_cut_ids = set(atlas_by_id)
    work_cuts = atlas_cuts if cuts is None else _cut_rows(cuts)
    _require(
        all(
            getattr(row, "cut_id") in atlas_by_id
            and row == atlas_by_id[getattr(row, "cut_id")]
            for row in work_cuts
        ),
        "synthesis work partition altered a cut from its global atlas",
    )
    if contract_atlas is None:
        from u3_plan23_contracts import compile_hole_contracts

        contract_atlas = compile_hole_contracts(cut_atlas=cut_atlas)
    compatible = {
        str(getattr(row, "cut_id"))
        for row in getattr(contract_atlas, "contracts", ())
        if getattr(row, "suffix_compatible", False)
    }
    if eligible_cut_ids is not None:
        requested = set(eligible_cut_ids)
        _require(requested
                 and requested <= atlas_cut_ids,
                 "eligible synthesis cuts are not in the seven-arm atlas")
        compatible &= requested
    considered_cut_ids = tuple(sorted(
        getattr(row, "cut_id") for row in work_cuts
        if eligible_cut_ids is None or getattr(row, "cut_id") in requested
    ))
    global_eligible_cuts = tuple(
        row for row in atlas_cuts if getattr(row, "cut_id") in compatible
    )
    eligible_work_cuts = tuple(
        row for row in work_cuts if getattr(row, "cut_id") in compatible
    )
    if not global_eligible_cuts or not eligible_work_cuts:
        return SynthesisNotRun.create(
            cut_atlas_id=_atlas_id(cut_atlas),
            contract_atlas_id=_contract_atlas_id(contract_atlas),
            considered_cut_ids=considered_cut_ids,
        )
    selected_cuts = _cut_rows(eligible_work_cuts)
    global_descriptor_cuts = _cut_rows(global_eligible_cuts)
    source = _source_terms_from_atlas(cut_atlas)
    source_bindings = _source_bindings_from_atlas(cut_atlas)
    _require(
        source and all(type(row) is TermWitness for row in source)
        and type(maximum_support_rows) is int
        and 0 <= maximum_support_rows <= MAX_SUPPORT_ROWS
        and type(maximum_retained_supports) is int
        and 0 <= maximum_retained_supports <= MAX_RETAINED_INCIDENT_SUPPORTS
        and type(maximum_signing_candidates) is int
        and 0 <= maximum_signing_candidates <= MAX_SIGNING_CANDIDATES,
        "target synthesis source or bounds are malformed",
    )
    schedule = target_support_schedule(selected_cuts)
    upstream_id = _atlas_id(cut_atlas)

    # The concrete records are supplied by plan23_records.  Their create
    # methods own schema validation; this module supplies only literal data.
    from plan23_records import (
        SynthesisCursor, TargetAtomIncidence, TargetShellDescriptor,
        TargetSynthesisResult,
    )

    cut_groups: dict[str, list[object]] = {}
    # Descriptor identity belongs to the complete eligible atlas, not to a
    # caller's work partition.  Otherwise the same mathematical candidate
    # receives a different shell/candidate ID in a chunked run.
    for cut in global_descriptor_cuts:
        cut_groups.setdefault(_full_class_id(
            getattr(cut, "missing_witness")
        ), []).append(cut)
    descriptors = []
    descriptor_by_cut: dict[str, object] = {}
    for _, members in sorted(cut_groups.items()):
        target = min(
            (getattr(row, "missing_witness") for row in members),
            key=lambda row: (row.term_sha256, row.factors),
        )
        member_ids = tuple(sorted(getattr(row, "cut_id") for row in members))
        supporting_corners = tuple(sorted({
            _normal_corner(corner)
            for row in members for corner in getattr(row, "supporting_corners")
        }))
        descriptor = TargetShellDescriptor.create(
            target_witness=target,
            cut_ids=member_ids,
            supporting_corners=supporting_corners,
            overlap_words=tuple(overlap_word(row)
                                for row in supporting_corners),
            relation_weights=(3,),
            signing_domain="unit_integral",
            orientation_scope="both_operational_orientations",
            maximum_new_atoms=1,
            maximum_inherited_connectors=1,
            maximum_peak_weight=32,
        )
        descriptors.append(descriptor)
        for cut_id in member_ids:
            descriptor_by_cut[cut_id] = descriptor
    descriptors = tuple(sorted(descriptors, key=lambda row: row.shell_id))

    _require(
        len(schedule) <= maximum_support_rows,
        "target support schedule exceeds the explicit preflight bound",
    )
    incident_schedule = tuple(row for row in schedule
                              if row.target_support_incident)
    _require(
        len(incident_schedule) <= maximum_retained_supports,
        "target-incident support population exceeds the explicit bound",
    )
    all_incidences = []

    for row in schedule:
        if not row.target_support_incident:
            continue
        classes = affine_signing_classes(row.local_atom_index, row.corner)
        for signing in classes:
            for orientation in (-1, 1):
                terms = _oriented_terms(signing, orientation)
                required, produced = _sides(terms)
                endpoint = next(
                    item for item in required + produced
                    if item.column == row.target_witness.column
                )
                disposition = classify_endpoint(row.target_witness, endpoint)
                _require(disposition != "no_incidence",
                         "incident atom lost its literal target endpoint")
                present, missing = _source_disposition(
                    required, source_bindings,
                )
                target_produced = any(
                    item.column == row.target_witness.column
                    and classify_endpoint(row.target_witness, item)
                    in {"exact_full_witness", "gauge_equivalent"}
                    for item in produced
                )
                extras = tuple(
                    item for item in produced
                    if not (target_produced
                            and item.column == row.target_witness.column
                            and classify_endpoint(row.target_witness, item)
                            in {"exact_full_witness", "gauge_equivalent"})
                )
                endpoint_term = next(
                    item for item in terms
                    if item.column_index == row.target_witness.column
                )
                incidence = TargetAtomIncidence.create(
                    shell_id=getattr(descriptor_by_cut[row.cut_id], "shell_id"),
                    cut_ids=(row.cut_id,),
                    target_witness=row.target_witness,
                    source_corner=row.corner,
                    overlap_word=row.corner_overlap_word,
                    atom_index=row.local_atom_index,
                    relation_weight=3,
                    support_id=row.row_id,
                    match_disposition=disposition,
                    required_terms=required,
                    produced_terms=produced,
                    source_present=present,
                    missing_from_source=missing,
                    extra_produced_terms=tuple(sorted(
                        extras, key=lambda item: (
                            item.term_key, _full_class_id(item),
                            item.term_sha256,
                        ),
                    )),
                    signing=tuple(
                        value
                        for term in terms
                        for value in (
                            (term.presentation_sign,)
                            + tuple(coefficient for factor in term.factors
                                    for coefficient in factor if coefficient)
                        )
                    ),
                    orientation=("toward_target" if endpoint_term.presentation_sign == 1
                                 else "away_from_target"),
                    provenance_ids=tuple(sorted((
                        upstream_id, row.row_id, signing.class_id,
                    ))),
                    exact_zero=True,
                )
                all_incidences.append(incidence)

    all_incidences = tuple(sorted(
        all_incidences, key=lambda row: row.candidate_id,
    ))
    candidate_schedule_sha256 = stable_digest(
        [row.candidate_id for row in all_incidences]
    )
    prefix = all_incidences[:maximum_signing_candidates]
    complete = len(prefix) == len(all_incidences)
    cursor_object = None
    if not complete:
        next_candidate = all_incidences[len(prefix)]
        cursor_object = SynthesisCursor.create(
            shell_id=next_candidate.shell_id,
            schedule_sha256=candidate_schedule_sha256,
            next_ordinal=len(prefix),
            next_candidate_id=next_candidate.candidate_id,
            processed_count=len(prefix),
            processed_prefix_sha256=stable_digest(
                [row.candidate_id for row in prefix]
            ),
            maximum_candidates=maximum_signing_candidates,
            stop_reason="maximum_candidates",
        )
    if cursor is not None:
        # Resumption recomputes the prefix, then requires the previous
        # inclusive checkpoint to be exactly the corresponding prefix of the
        # enlarged deterministic run.  It never trusts serialized candidates.
        _require(
            type(cursor) is SynthesisCursor
            and cursor.schedule_sha256 == candidate_schedule_sha256
            and cursor.next_ordinal < len(all_incidences)
            and all_incidences[cursor.next_ordinal].candidate_id
            == cursor.next_candidate_id
            and stable_digest([
                row.candidate_id
                for row in all_incidences[:cursor.processed_count]
            ]) == cursor.processed_prefix_sha256
            and maximum_signing_candidates >= cursor.processed_count,
            "synthesis resume cursor differs from its inclusive live prefix",
        )

    # Keep the full five-way matrix explicit, including measured zeroes.  A
    # no-incidence row is a support query; the other four cells count signed,
    # oriented endpoint candidates retained in this transactional prefix.
    reported_counts = Counter({name: 0 for name in MATCH_DISPOSITIONS})
    reported_counts["no_incidence"] = sum(
        not row.target_support_incident for row in schedule
    )
    reported_counts.update(row.match_disposition for row in prefix)
    selected = tuple(sorted(
        row.candidate_id for row in prefix
        if row.match_disposition in {
            "exact_full_witness", "gauge_equivalent",
        }
        and row.orientation == "toward_target"
        and not row.missing_from_source
    ))
    result = TargetSynthesisResult.create(
        shells=descriptors,
        disposition_counts=tuple(sorted(reported_counts.items())),
        incidences=prefix,
        selected_candidate_ids=selected,
        cursor=cursor_object,
    )
    return result


def compile_target_synthesis(*args: object, **kwargs: object) -> object:
    """Compatibility name for the public Plan-23 synthesis shell."""

    return compile_synthesis_shell(*args, **kwargs)


__all__ = [
    "MATCH_DISPOSITIONS", "MAX_RETAINED_INCIDENT_SUPPORTS",
    "MAX_SIGNING_CANDIDATES", "MAX_SUPPORT_ROWS", "AffineSigningClass",
    "Plan23SynthesisError", "SynthesisNotRun", "TargetSupportRow",
    "affine_signing_classes", "classify_endpoint", "compile_synthesis_shell",
    "compile_target_synthesis", "overlap_word",
    "target_incidence_sizing", "target_support_schedule",
]
