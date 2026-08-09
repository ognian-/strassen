#!/usr/bin/env python3
"""Independent certificates for the fixed Plan-5 transition presentation.

The mathematical proof is in ``transition_presentation.md``.  This module is
an engineering verifier for its primary finite certificates; running it is not
a substitute for the assembly and faithfulness proof.

Scope: GF(2), support cap two, matrix format <2,2,2>, the pinned 1,000-gadget
dictionary and the pinned ordered list of 34,500 weight-three/four atoms.
"""

from __future__ import annotations

from dataclasses import dataclass
from hashlib import sha256
import json
import os
from pathlib import Path
import pickletools
import stat
from typing import Sequence

from gadget_universe import build_universe
from secondary_syzygies import (
    ATOM_BOUNDARY_RANK,
    HIGHER_RELATION_NULLITY,
    MOVE_ATOM_COUNT,
    PERSISTED_MOVES_SHA256,
    WEIGHT3_ATOM_COUNT,
    WEIGHT4_ATOM_COUNT,
    higher_relation_certificate,
)
from uniform_search import strassen_keys


ROOT = Path(__file__).resolve().parent
ATOM_FIXTURE_PATH = ROOT / "u2_syzygies_w4.json"
PATH_WITNESS_PATH = ROOT / "u_dstar_witness.pkl"
PATH_WITNESS_SHA256 = (
    "e66a240287c6faf02c604b0b317279fc35f84bf889e5df1e71cc66bbd7ab79ad"
)
MAX_ATOM_FIXTURE_BYTES = 2_000_000
MAX_PATH_WITNESS_BYTES = 2_048

GADGET_MODULE_DIMENSION = 1_000
TENSOR_MODULE_DIMENSION = 64
SOLUTION_SPACE_DIMENSION = 936
PATH_LENGTH = 11
NEUTRAL_AT_NAIVE_COUNT = 24
TRANSITION_THEOREM_TAG = "[THM P5-TRANSITION-PRESENTATION/U2-GF2]"
SCOPE = "GF(2), support-cap-2, n=2, fixed ordered 34,500-atom presentation"

# The signed-lift signing problem is admitted only below these deterministic
# algebraic work ceilings.  The values are part of the evidence contract and
# are checked before elimination starts; they are not wall-clock limits.
MAX_SIGN_VARIABLES_PER_ATOM = 16
MAX_SIGN_EQUATIONS_PER_ATOM = 16
MAX_SIGN_ROW_XORS_PER_ATOM = 512
MAX_TOTAL_SIGN_ROW_XORS = 8_000_000

# Exact saturated-kernel/Smith work is deliberately not attempted past this
# sparse-matrix admission envelope.  The fixed lifted boundary has 34,500
# columns, so it is recorded as capped-inconclusive rather than guessed.
INTEGER_ALGEBRA_MAX_ROWS = 4_096
INTEGER_ALGEBRA_MAX_COLUMNS = 8_192
INTEGER_ALGEBRA_MAX_NONZEROS = 200_000


class TransitionVerificationError(ValueError):
    """A fixed-presentation fixture or certificate is malformed."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise TransitionVerificationError(message)


def _read_bounded_regular(path: Path, maximum: int, expected_hash: str) -> bytes:
    if not isinstance(path, Path):
        raise TransitionVerificationError("certificate path must be pathlib.Path")
    try:
        before = path.lstat()
    except OSError as exc:
        raise TransitionVerificationError("certificate fixture is missing") from exc
    if stat.S_ISLNK(before.st_mode) or not stat.S_ISREG(before.st_mode):
        raise TransitionVerificationError(
            "certificate fixture must be a regular non-symlink file"
        )
    if before.st_size > maximum:
        raise TransitionVerificationError("certificate fixture exceeds its byte cap")
    flags = os.O_RDONLY | getattr(os, "O_CLOEXEC", 0)
    if hasattr(os, "O_NOFOLLOW"):
        flags |= os.O_NOFOLLOW
    try:
        descriptor = os.open(path, flags)
    except OSError as exc:
        raise TransitionVerificationError("certificate fixture cannot be opened") from exc
    try:
        opened = os.fstat(descriptor)
        if (not stat.S_ISREG(opened.st_mode)
                or (opened.st_dev, opened.st_ino) != (before.st_dev, before.st_ino)
                or opened.st_size > maximum):
            raise TransitionVerificationError("certificate fixture changed during open")
        chunks: list[bytes] = []
        remaining = maximum + 1
        while remaining:
            block = os.read(descriptor, min(65_536, remaining))
            if not block:
                break
            chunks.append(block)
            remaining -= len(block)
        payload = b"".join(chunks)
    except OSError as exc:
        raise TransitionVerificationError("certificate fixture cannot be read") from exc
    finally:
        os.close(descriptor)
    if len(payload) > maximum:
        raise TransitionVerificationError("certificate fixture exceeds its byte cap")
    if sha256(payload).hexdigest() != expected_hash:
        raise TransitionVerificationError("certificate fixture hash is not pinned")
    return payload


def _strict_json_loads(payload: bytes) -> object:
    def pairs(values: list[tuple[str, object]]) -> dict[str, object]:
        output: dict[str, object] = {}
        for key, value in values:
            if type(key) is not str or key in output:
                raise TransitionVerificationError(
                    "atom fixture has a duplicate or non-string JSON key"
                )
            output[key] = value
        return output

    try:
        return json.loads(
            payload.decode("utf-8"), object_pairs_hook=pairs,
            parse_float=lambda _: (_ for _ in ()).throw(
                TransitionVerificationError("atom fixture contains a float")
            ),
            parse_constant=lambda _: (_ for _ in ()).throw(
                TransitionVerificationError("atom fixture contains a nonfinite value")
            ),
        )
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise TransitionVerificationError("atom fixture is not strict JSON") from exc


def load_primary_atoms(path: Path = ATOM_FIXTURE_PATH) -> tuple[tuple[int, ...], ...]:
    """Load the pinned atom table independently of ``secondary_syzygies``."""

    payload = _read_bounded_regular(path, MAX_ATOM_FIXTURE_BYTES,
                                    PERSISTED_MOVES_SHA256)
    document = _strict_json_loads(payload)
    _require(type(document) is dict and set(document) == {"3", "4"},
             "atom fixture requires exactly weights three and four")
    output: list[tuple[int, ...]] = []
    for weight, count in ((3, WEIGHT3_ATOM_COUNT), (4, WEIGHT4_ATOM_COUNT)):
        rows = document[str(weight)]
        _require(type(rows) is list and len(rows) == count,
                 "atom fixture has the wrong stratum count")
        normalized: list[tuple[int, ...]] = []
        for row in rows:
            _require(type(row) is list and len(row) == weight,
                     "atom support has the wrong weight")
            _require(all(type(value) is int and 0 <= value < GADGET_MODULE_DIMENSION
                         for value in row),
                     "atom support has a noncanonical coordinate")
            support = tuple(row)
            _require(tuple(sorted(set(support))) == support,
                     "atom support is not a sorted set")
            normalized.append(support)
        _require(normalized == sorted(normalized),
                 "atom stratum order is not deterministic")
        output.extend(normalized)
    atoms = tuple(output)
    _require(len(atoms) == MOVE_ATOM_COUNT and len(set(atoms)) == MOVE_ATOM_COUNT,
             "atom fixture is incomplete or duplicated")
    return atoms


def _safe_path_words(path: Path = PATH_WITNESS_PATH) -> tuple[int, ...]:
    """Decode the pinned list-of-integers pickle without executing pickle code."""

    payload = _read_bounded_regular(path, MAX_PATH_WITNESS_BYTES,
                                    PATH_WITNESS_SHA256)
    try:
        operations = tuple(pickletools.genops(payload))
    except (ValueError, IndexError) as exc:
        raise TransitionVerificationError("path witness pickle is malformed") from exc
    allowed = {
        "PROTO", "FRAME", "EMPTY_LIST", "MEMOIZE", "MARK", "LONG1",
        "LONG4", "BININT", "BININT1", "BININT2", "APPENDS", "STOP",
    }
    _require(all(op.name in allowed for op, _, _ in operations),
             "path witness contains an executable or unsupported pickle opcode")
    names = tuple(op.name for op, _, _ in operations)
    _require(names[:5] == ("PROTO", "FRAME", "EMPTY_LIST", "MEMOIZE", "MARK")
             and names[-2:] == ("APPENDS", "STOP")
             and names.count("STOP") == 1,
             "path witness is not the canonical inert integer-list encoding")
    words = tuple(arg for op, arg, _ in operations
                  if op.name in {"LONG1", "LONG4", "BININT", "BININT1", "BININT2"})
    _require(len(words) == PATH_LENGTH
             and all(type(word) is int and 0 < word < (1 << GADGET_MODULE_DIMENSION)
                     for word in words),
             "path witness does not contain exactly eleven bounded integers")
    return words


def _boundary(support: Sequence[int]) -> int:
    value = 0
    for coordinate in support:
        value ^= 1 << coordinate
    return value


def _rank(vectors: Sequence[int]) -> int:
    basis: dict[int, int] = {}
    for vector in vectors:
        residual = vector
        while residual:
            pivot = residual.bit_length() - 1
            if pivot in basis:
                residual ^= basis[pivot]
            else:
                basis[pivot] = residual
                break
    return len(basis)


def _greedy_weight3_basis(
    atoms: Sequence[tuple[int, ...]],
) -> tuple[tuple[int, ...], dict[int, tuple[int, int]]]:
    basis: dict[int, tuple[int, int]] = {}
    selected: list[int] = []
    for atom_index, support in enumerate(atoms[:WEIGHT3_ATOM_COUNT]):
        residual = _boundary(support)
        coordinates = 0
        while residual:
            pivot = residual.bit_length() - 1
            if pivot not in basis:
                basis[pivot] = (residual, coordinates ^ (1 << len(selected)))
                selected.append(atom_index)
                break
            row, row_coordinates = basis[pivot]
            residual ^= row
            coordinates ^= row_coordinates
    return tuple(selected), basis


def _reduce_with_basis(value: int, basis: dict[int, tuple[int, int]]) -> tuple[int, int]:
    residual = value
    coordinates = 0
    while residual:
        pivot = residual.bit_length() - 1
        if pivot not in basis:
            break
        row, row_coordinates = basis[pivot]
        residual ^= row
        coordinates ^= row_coordinates
    return residual, coordinates


def weight3_atom_word_for_boundary(boundary: int) -> tuple[int, ...]:
    """Return the deterministic certified weight-three-basis word for ``boundary``."""

    _require(type(boundary) is int
             and 0 <= boundary < (1 << GADGET_MODULE_DIMENSION),
             "requested boundary is not a canonical gadget vector")
    atoms = load_primary_atoms()
    selected, basis = _greedy_weight3_basis(atoms)
    residual, coordinates = _reduce_with_basis(boundary, basis)
    _require(residual == 0, "requested boundary is outside the certified S span")
    return tuple(
        _boundary(atoms[selected[position]])
        for position in range(len(selected))
        if (coordinates >> position) & 1
    )


def _named_gadget(gadget: object) -> tuple[frozenset[str], ...]:
    sides = gadget  # fixed ``build_universe`` payload
    labels = []
    for side, prefix in zip(sides, ("A", "B", "C")):  # type: ignore[arg-type]
        labels.append(frozenset(f"{prefix}{i + 1}{j + 1}" for i, j in side))
    return tuple(labels)


def _fixed_endpoints(
    gadgets: Sequence[object], naive: Sequence[int],
) -> tuple[int, int, tuple[int, ...]]:
    name_to_index = {_named_gadget(gadget): index
                     for index, gadget in enumerate(gadgets)}
    strassen = tuple(name_to_index[key] for key in strassen_keys())
    naive_state = _boundary(naive)
    strassen_state = _boundary(strassen)
    return naive_state, strassen_state, strassen


def _construct_compact_kernel(
    boundaries: Sequence[int],
) -> tuple[tuple[int, ...], tuple[int, ...], tuple[int, ...]]:
    echelon: dict[int, tuple[int, int]] = {}
    pivots: list[int] = []
    nonpivots: list[int] = []
    reconstructions: list[int] = []
    for atom_index, boundary in enumerate(boundaries):
        residual = boundary
        coordinates = 0
        while residual:
            pivot = residual.bit_length() - 1
            if pivot not in echelon:
                position = len(pivots)
                pivots.append(atom_index)
                echelon[pivot] = (residual, coordinates ^ (1 << position))
                break
            row, row_coordinates = echelon[pivot]
            residual ^= row
            coordinates ^= row_coordinates
        else:
            nonpivots.append(atom_index)
            reconstructions.append(coordinates)
    return tuple(pivots), tuple(nonpivots), tuple(reconstructions)


@dataclass(frozen=True)
class TransitionBundle:
    atoms: tuple[tuple[int, ...], ...]
    pivot_atom_indices: tuple[int, ...]
    nonpivot_atom_indices: tuple[int, ...]
    nonpivot_reconstruction_masks: tuple[int, ...]
    path_words: tuple[int, ...]


def _trusted_atom_table(value: object, label: str) -> tuple[tuple[int, ...], ...]:
    """Validate a complete atom table before performing value operations on it."""

    _require(type(value) is tuple and len(value) == MOVE_ATOM_COUNT,
             f"{label} must be the exact fixed-length atom tuple")
    rows = value
    _require(all(type(row) is tuple for row in rows),
             f"{label} contains a non-tuple atom row")
    _require(all(len(row) == (3 if index < WEIGHT3_ATOM_COUNT else 4)
                 for index, row in enumerate(rows)),
             f"{label} contains an atom row of the wrong fixed length")
    _require(all(type(coordinate) is int
                 for row in rows for coordinate in row),
             f"{label} contains a non-exact integer coordinate")
    _require(all(0 <= coordinate < GADGET_MODULE_DIMENSION
                 for row in rows for coordinate in row),
             f"{label} contains an out-of-range gadget coordinate")
    _require(all(tuple(sorted(set(row))) == row for row in rows),
             f"{label} contains a noncanonical atom support")
    _require(tuple(rows[:WEIGHT3_ATOM_COUNT])
             == tuple(sorted(rows[:WEIGHT3_ATOM_COUNT]))
             and tuple(rows[WEIGHT3_ATOM_COUNT:])
             == tuple(sorted(rows[WEIGHT3_ATOM_COUNT:])),
             f"{label} atom strata are not deterministically ordered")
    _require(len(set(rows)) == MOVE_ATOM_COUNT,
             f"{label} contains duplicate atoms")
    return tuple(tuple(coordinate for coordinate in row) for row in rows)


def _trusted_transition_bundle(value: object) -> TransitionBundle:
    """Return a primitive-only bundle after complete bounded schema validation."""

    _require(type(value) is TransitionBundle,
             "bundle verifier requires the exact TransitionBundle type")
    atoms = _trusted_atom_table(value.atoms, "bundle atom table")
    fields = (
        (value.pivot_atom_indices, ATOM_BOUNDARY_RANK, "pivot indices"),
        (value.nonpivot_atom_indices, HIGHER_RELATION_NULLITY,
         "nonpivot indices"),
        (value.nonpivot_reconstruction_masks, HIGHER_RELATION_NULLITY,
         "reconstruction masks"),
        (value.path_words, PATH_LENGTH, "path words"),
    )
    _require(all(type(field) is tuple and len(field) == expected_length
                 for field, expected_length, _ in fields),
             "bundle scalar tuples have the wrong exact type or fixed length")
    _require(all(type(item) is int
                 for field, _, _ in fields for item in field),
             "bundle scalar tuple contains a non-exact integer")
    pivots = tuple(value.pivot_atom_indices)
    nonpivots = tuple(value.nonpivot_atom_indices)
    masks = tuple(value.nonpivot_reconstruction_masks)
    path = tuple(value.path_words)
    _require(all(0 <= index < MOVE_ATOM_COUNT for index in pivots + nonpivots),
             "bundle kernel index is outside the atom range")
    _require(len(set(pivots)) == len(pivots)
             and len(set(nonpivots)) == len(nonpivots)
             and not (set(pivots) & set(nonpivots))
             and set(pivots) | set(nonpivots) == set(range(MOVE_ATOM_COUNT)),
             "bundle pivots/nonpivots do not form an exact partition")
    _require(all(0 <= mask < (1 << ATOM_BOUNDARY_RANK) for mask in masks),
             "bundle reconstruction mask exceeds the pivot coordinate range")
    _require(all(0 < word < (1 << GADGET_MODULE_DIMENSION) for word in path),
             "bundle path word is zero or outside the gadget coordinate range")
    return TransitionBundle(atoms, pivots, nonpivots, masks, path)


def transition_bundle() -> TransitionBundle:
    atoms = load_primary_atoms()
    certificate = higher_relation_certificate()
    return TransitionBundle(
        atoms,
        tuple(certificate.pivot_atom_indices),
        tuple(certificate.nonpivot_atom_indices),
        tuple(certificate.nonpivot_reconstruction_masks),
        _safe_path_words(),
    )


def verify_transition_bundle(bundle: TransitionBundle) -> dict[str, object]:
    """Recompute every theorem component from the fixed primary fixtures."""

    bundle = _trusted_transition_bundle(bundle)
    registered_atoms = load_primary_atoms()
    _require(bundle.atoms == registered_atoms,
             "bundle atom table differs from the pinned primary fixture")
    boundaries = tuple(_boundary(support) for support in bundle.atoms)

    gadgets, tensor_masks, _, naive, *_ = build_universe(2, cap=2)
    _require(len(gadgets) == GADGET_MODULE_DIMENSION
             and len(tensor_masks) == GADGET_MODULE_DIMENSION,
             "fixed gadget universe changed")
    tensor_rank = _rank(tuple(tensor_masks))
    _require(tensor_rank == TENSOR_MODULE_DIMENSION,
             "gadget evaluation rank changed")
    epsilon_zero = True
    for support in bundle.atoms:
        evaluation = 0
        for gadget in support:
            evaluation ^= tensor_masks[gadget]
        if evaluation:
            epsilon_zero = False
            break
    _require(epsilon_zero, "one atom has nonzero epsilon boundary")

    weight3_rank = _rank(boundaries[:WEIGHT3_ATOM_COUNT])
    all_rank = _rank(boundaries)
    _require(weight3_rank == all_rank == SOLUTION_SPACE_DIMENSION,
             "weight-three atoms no longer span the full kernel")
    selected, weight3_basis = _greedy_weight3_basis(bundle.atoms)
    _require(len(selected) == SOLUTION_SPACE_DIMENSION,
             "greedy weight-three basis lost independence")

    naive_state, strassen_state, strassen = _fixed_endpoints(gadgets, naive)
    dstar = naive_state ^ strassen_state
    residual, dstar_coordinates = _reduce_with_basis(dstar, weight3_basis)
    _require(residual == 0 and dstar_coordinates.bit_count() == 25,
             "d* no longer has the certified 25-basis-atom reduction")

    recomputed = _construct_compact_kernel(boundaries)
    _require(recomputed == (
        bundle.pivot_atom_indices,
        bundle.nonpivot_atom_indices,
        bundle.nonpivot_reconstruction_masks,
    ), "compact kernel certificate differs from independent elimination")
    _require(len(bundle.pivot_atom_indices) == ATOM_BOUNDARY_RANK
             and len(bundle.nonpivot_atom_indices) == HIGHER_RELATION_NULLITY,
             "kernel rank/nullity dimensions changed")
    pivot_boundaries = tuple(boundaries[index]
                             for index in bundle.pivot_atom_indices)
    _require(_rank(pivot_boundaries) == ATOM_BOUNDARY_RANK,
             "pivot atom boundaries are dependent")
    for atom_index, mask in zip(bundle.nonpivot_atom_indices,
                                bundle.nonpivot_reconstruction_masks):
        _require(type(atom_index) is int and type(mask) is int and mask >= 0,
                 "kernel certificate has a noncanonical scalar")
        reconstruction = 0
        remaining = mask
        while remaining:
            bit = remaining & -remaining
            reconstruction ^= pivot_boundaries[bit.bit_length() - 1]
            remaining ^= bit
        _require(reconstruction == boundaries[atom_index],
                 "kernel certificate has a false nonpivot reconstruction")

    # Each R3 relation is e_nonpivot plus a pivot-supported reconstruction.
    # Projection to the ordered nonpivot coordinates is therefore the identity
    # matrix.  This is an exact rank/injectivity certificate for i: K -> A,
    # without materializing a 33,564 by 34,500 dense matrix.
    relation_cell_dimension = len(bundle.nonpivot_atom_indices)
    relation_inclusion_rank = len(set(bundle.nonpivot_atom_indices))
    relation_inclusion_kernel_dimension = (
        relation_cell_dimension - relation_inclusion_rank
    )
    one_cell_quotient_dimension = len(bundle.atoms) - relation_inclusion_rank
    _require(relation_cell_dimension == HIGHER_RELATION_NULLITY
             and relation_inclusion_rank == HIGHER_RELATION_NULLITY
             and relation_inclusion_kernel_dimension == 0
             and one_cell_quotient_dimension == SOLUTION_SPACE_DIMENSION
             and one_cell_quotient_dimension == all_rank,
             "relation-cell inclusion rank or quotient arithmetic changed")

    atom_lookup = {boundary: index for index, boundary in enumerate(boundaries)}
    _require(len(bundle.path_words) == PATH_LENGTH
             and all(type(word) is int and word in atom_lookup
                     for word in bundle.path_words),
             "path witness contains a word outside the pinned atom set")
    path_xor = 0
    state = naive_state
    weight_profile = [state.bit_count()]
    atom_indices = []
    for word in bundle.path_words:
        _require(word != 0, "path contains a zero move")
        atom_indices.append(atom_lookup[word])
        path_xor ^= word
        state ^= word
        weight_profile.append(state.bit_count())
    _require(path_xor == dstar and state == strassen_state,
             "eleven-move witness does not connect the fixed endpoints")
    _require(weight_profile == [8, 10, 13, 13, 15, 13, 11, 13, 11, 11, 9, 7],
             "pinned path intermediate profile changed")

    neutral = sum(1 for boundary in boundaries
                  if (naive_state ^ boundary).bit_count() == naive_state.bit_count())
    _require(neutral == NEUTRAL_AT_NAIVE_COUNT,
             "source-relative neutral-toggle count changed")

    return {
        "scope": SCOPE,
        "gadget_module_dimension": GADGET_MODULE_DIMENSION,
        "tensor_evaluation_rank": tensor_rank,
        "solution_space_dimension": SOLUTION_SPACE_DIMENSION,
        "atom_count": len(boundaries),
        "weight3_atom_count": WEIGHT3_ATOM_COUNT,
        "weight4_atom_count": WEIGHT4_ATOM_COUNT,
        "weight3_span_rank": weight3_rank,
        "all_atom_boundary_rank": all_rank,
        "epsilon_boundary_zero_for_every_atom": epsilon_zero,
        "greedy_weight3_basis_size": len(selected),
        "dstar_weight": dstar.bit_count(),
        "dstar_weight3_basis_support_count": dstar_coordinates.bit_count(),
        "kernel_basis_dimension": len(bundle.nonpivot_atom_indices),
        "kernel_basis_independent": True,
        "kernel_basis_spans": True,
        "relation_cell_module_dimension": relation_cell_dimension,
        "relation_cell_inclusion_rank": relation_inclusion_rank,
        "relation_cell_inclusion_kernel_dimension": (
            relation_inclusion_kernel_dimension
        ),
        "one_cell_quotient_dimension": one_cell_quotient_dimension,
        "path_length": len(bundle.path_words),
        "path_atom_indices": atom_indices,
        "path_weight_profile": weight_profile,
        "path_total_cost_effect": weight_profile[-1] - weight_profile[0],
        "path_every_arrow_nonincreasing_claimed": False,
        "neutral_at_naive_count": neutral,
        "neutrality_at_arbitrary_sources_claimed": False,
        "strassen_gadget_indices": list(strassen),
        "exact_word_distance_claimed": False,
    }


@dataclass(frozen=True)
class SignedVariant:
    row_id: int
    gadget_index: int
    pattern: int


@dataclass(frozen=True)
class LiftOccurrence:
    row_id: int
    coefficient: int


@dataclass(frozen=True)
class LiftedAtom:
    atom_index: int
    occurrences: tuple[LiftOccurrence, ...]
    sign_variables: int
    sign_equations: int
    row_xors: int


@dataclass(frozen=True)
class SignedLiftCertificate:
    variants: tuple[SignedVariant, ...]
    lifted_atoms: tuple[LiftedAtom, ...]
    payload_sha256: str
    total_row_xors: int


def _trusted_signed_lift_certificate(
    value: object,
) -> SignedLiftCertificate:
    """Validate every nested field before equality, hashing, or arithmetic."""

    _require(type(value) is SignedLiftCertificate,
             "signed-lift verifier requires the exact certificate type")
    _require(type(value.variants) is tuple and len(value.variants) == 4_096,
             "signed-variant table has the wrong exact type or fixed length")
    _require(type(value.lifted_atoms) is tuple
             and len(value.lifted_atoms) == MOVE_ATOM_COUNT,
             "lifted-atom table has the wrong exact type or fixed length")
    _require(type(value.payload_sha256) is str
             and len(value.payload_sha256) == 64
             and all(character in "0123456789abcdef"
                     for character in value.payload_sha256),
             "signed-lift payload SHA-256 is malformed")
    _require(type(value.total_row_xors) is int,
             "signed-lift aggregate work is not an exact integer")
    _require(all(type(variant) is SignedVariant for variant in value.variants),
             "signed-variant table contains a noncanonical row object")
    _require(all(type(variant.row_id) is int
                 and type(variant.gadget_index) is int
                 and type(variant.pattern) is int
                 for variant in value.variants),
             "signed-variant row contains a non-exact integer")
    _require(all(type(lift) is LiftedAtom for lift in value.lifted_atoms),
             "lifted-atom table contains a noncanonical row object")
    _require(all(type(lift.atom_index) is int
                 and type(lift.sign_variables) is int
                 and type(lift.sign_equations) is int
                 and type(lift.row_xors) is int
                 and type(lift.occurrences) is tuple
                 for lift in value.lifted_atoms),
             "lifted-atom row has a malformed scalar or occurrence container")
    _require(all(len(lift.occurrences)
                 == (3 if position < WEIGHT3_ATOM_COUNT else 4)
                 for position, lift in enumerate(value.lifted_atoms)),
             "lifted-atom occurrence tuple has the wrong fixed length")
    _require(all(type(occurrence) is LiftOccurrence
                 for lift in value.lifted_atoms
                 for occurrence in lift.occurrences),
             "lifted-atom row contains a noncanonical occurrence object")
    _require(all(type(occurrence.row_id) is int
                 and type(occurrence.coefficient) is int
                 for lift in value.lifted_atoms
                 for occurrence in lift.occurrences),
             "lift occurrence contains a non-exact integer")

    _require(0 <= value.total_row_xors <= MAX_TOTAL_SIGN_ROW_XORS,
             "signed-lift aggregate work exceeds its declared range")
    _require(all(0 <= variant.row_id < 4_096
                 and 0 <= variant.gadget_index < GADGET_MODULE_DIMENSION
                 and 0 <= variant.pattern < 8
                 for variant in value.variants),
             "signed-variant row has an out-of-range identity or pattern")
    _require(all(variant.row_id == position
                 for position, variant in enumerate(value.variants)),
             "signed-variant row identities are not canonical")
    _require(all(0 <= lift.atom_index < MOVE_ATOM_COUNT
                 and 0 <= lift.sign_variables <= MAX_SIGN_VARIABLES_PER_ATOM
                 and 0 <= lift.sign_equations <= MAX_SIGN_EQUATIONS_PER_ATOM
                 and 0 <= lift.row_xors <= MAX_SIGN_ROW_XORS_PER_ATOM
                 for lift in value.lifted_atoms),
             "lifted-atom identity or work metadata exceeds its declared range")
    _require(all(lift.atom_index == position
                 for position, lift in enumerate(value.lifted_atoms)),
             "lifted-atom identities are not canonical")
    _require(all(0 <= occurrence.row_id < 4_096
                 and occurrence.coefficient in (-1, 1)
                 for lift in value.lifted_atoms
                 for occurrence in lift.occurrences),
             "lift occurrence has an out-of-range row or coefficient")

    trusted_variants = tuple(SignedVariant(
        variant.row_id, variant.gadget_index, variant.pattern
    ) for variant in value.variants)
    trusted_lifts = tuple(LiftedAtom(
        lift.atom_index,
        tuple(LiftOccurrence(occurrence.row_id, occurrence.coefficient)
              for occurrence in lift.occurrences),
        lift.sign_variables,
        lift.sign_equations,
        lift.row_xors,
    ) for lift in value.lifted_atoms)
    return SignedLiftCertificate(
        trusted_variants, trusted_lifts, value.payload_sha256,
        value.total_row_xors,
    )


def _variant_bit_count(gadget: object) -> int:
    return sum(len(side) - 1 for side in gadget)  # type: ignore[arg-type]


def signed_variant_basis(gadgets: Sequence[object]) -> tuple[SignedVariant, ...]:
    variants: list[SignedVariant] = []
    for gadget_index, gadget in enumerate(gadgets):
        for pattern in range(1 << _variant_bit_count(gadget)):
            variants.append(SignedVariant(len(variants), gadget_index, pattern))
    _require(len(variants) == 4_096,
             "full canonical signed-variant ambient module changed")
    return tuple(variants)


def _variant_rows_by_key(
    variants: Sequence[SignedVariant],
) -> dict[tuple[int, int], int]:
    output: dict[tuple[int, int], int] = {}
    for position, variant in enumerate(variants):
        _require(type(variant) is SignedVariant
                 and variant.row_id == position
                 and type(variant.gadget_index) is int
                 and type(variant.pattern) is int,
                 "signed-variant basis is not canonical")
        key = (variant.gadget_index, variant.pattern)
        _require(key not in output, "signed-variant basis is duplicated")
        output[key] = position
    return output


def _variant_tensor(
    gadget: object, pattern: int,
) -> tuple[int, ...]:
    sides = gadget  # tuple of three support sets
    offset = 0
    signs: list[dict[tuple[int, int], int]] = []
    for side in sides:  # type: ignore[union-attr]
        ordered = sorted(side)
        side_signs = {ordered[0]: 1}
        for coordinate in ordered[1:]:
            side_signs[coordinate] = -1 if ((pattern >> offset) & 1) else 1
            offset += 1
        signs.append(side_signs)
    _require(pattern < (1 << offset), "signed variant pattern has excess bits")
    dense = [0] * TENSOR_MODULE_DIMENSION
    for a in sorted(sides[0]):  # type: ignore[index]
        for b in sorted(sides[1]):  # type: ignore[index]
            for c in sorted(sides[2]):  # type: ignore[index]
                coordinate = (((a[0] * 2 + a[1]) * 4
                               + (b[0] * 2 + b[1])) * 4
                              + (c[0] * 2 + c[1]))
                dense[coordinate] = signs[0][a] * signs[1][b] * signs[2][c]
    return tuple(dense)


def _atom_sign_system(
    atom: tuple[int, ...], gadgets: Sequence[object],
) -> tuple[list[tuple[int, int]], list[tuple[int | str, int, object]], int]:
    variable_map: dict[tuple[int, int | str, object], int] = {}
    descriptors: list[tuple[int | str, int, object]] = []
    for slot, gadget_index in enumerate(atom):
        variable_map[(slot, "overall", None)] = len(descriptors)
        descriptors.append(("overall", slot, None))
        gadget = gadgets[gadget_index]
        for side_index, side in enumerate(gadget):  # type: ignore[union-attr]
            for coordinate in sorted(side)[1:]:
                variable_map[(slot, side_index, coordinate)] = len(descriptors)
                descriptors.append((side_index, slot, coordinate))
    variable_count = len(descriptors)
    _require(variable_count <= MAX_SIGN_VARIABLES_PER_ATOM,
             "signed-lift variable cap exceeded")
    incidence: dict[tuple[tuple[int, int], ...], list[int]] = {}
    for slot, gadget_index in enumerate(atom):
        gadget = gadgets[gadget_index]
        for a in sorted(gadget[0]):  # type: ignore[index]
            for b in sorted(gadget[1]):  # type: ignore[index]
                for c in sorted(gadget[2]):  # type: ignore[index]
                    row = 1 << variable_map[(slot, "overall", None)]
                    cell = (a, b, c)
                    for side_index, coordinate in enumerate(cell):
                        key = (slot, side_index, coordinate)
                        if key in variable_map:
                            row ^= 1 << variable_map[key]
                    incidence.setdefault(cell, []).append(row)
    _require(all(len(rows) == 2 for rows in incidence.values()),
             "GF(2) atom has a cell multiplicity other than exactly two")
    equations = [(rows[0] ^ rows[1], 1) for rows in incidence.values()]
    _require(len(equations) <= MAX_SIGN_EQUATIONS_PER_ATOM,
             "signed-lift equation cap exceeded")
    return equations, descriptors, variable_count


def _solve_affine_sign_system(
    equations: Sequence[tuple[int, int]], variable_count: int,
) -> tuple[int | None, int, int | None]:
    """Highest-pivot GF(2) elimination; return solution or contradiction mask."""

    basis: dict[int, tuple[int, int, int]] = {}
    work = 0
    for equation_index, pair in enumerate(equations):
        _require(type(pair) is tuple and len(pair) == 2
                 and type(pair[0]) is int and type(pair[1]) is int
                 and pair[0] >= 0 and pair[0].bit_length() <= variable_count
                 and pair[1] in (0, 1),
                 "sign equation is malformed")
        row, rhs = pair
        provenance = 1 << equation_index
        while row:
            pivot = row.bit_length() - 1
            if pivot not in basis:
                basis[pivot] = (row, rhs, provenance)
                break
            pivot_row, pivot_rhs, pivot_provenance = basis[pivot]
            row ^= pivot_row
            rhs ^= pivot_rhs
            provenance ^= pivot_provenance
            work += 1
            _require(work <= MAX_SIGN_ROW_XORS_PER_ATOM,
                     "per-atom signed-lift elimination cap exceeded")
        else:
            if rhs:
                return None, work, provenance
    solution = 0
    for pivot in sorted(basis):
        row, rhs, _ = basis[pivot]
        lower = row & ((1 << pivot) - 1)
        if ((lower & solution).bit_count() & 1) ^ rhs:
            solution |= 1 << pivot
    _require(all((((row & solution).bit_count() & 1) == rhs)
                 for row, rhs in equations),
             "constructed signed-lift solution fails its equations")
    return solution, work, None


def _lift_payload_hash(lifts: Sequence[LiftedAtom], total_row_xors: int) -> str:
    digest = sha256(b"P5-signed-atom-lifts-v1\0")
    _require(type(total_row_xors) is int and total_row_xors >= 0,
             "lift payload has malformed aggregate work")
    digest.update(total_row_xors.to_bytes(8, "little"))
    for expected_index, lift in enumerate(lifts):
        _require(type(lift) is LiftedAtom and lift.atom_index == expected_index,
                 "lift table is reordered or malformed")
        digest.update(expected_index.to_bytes(4, "little"))
        _require(type(lift.sign_variables) is int
                 and type(lift.sign_equations) is int
                 and type(lift.row_xors) is int
                 and 0 <= lift.sign_variables <= 65_535
                 and 0 <= lift.sign_equations <= 65_535
                 and 0 <= lift.row_xors <= 65_535,
                 "lift work metadata is malformed")
        digest.update(lift.sign_variables.to_bytes(2, "little"))
        digest.update(lift.sign_equations.to_bytes(2, "little"))
        digest.update(lift.row_xors.to_bytes(2, "little"))
        for occurrence in lift.occurrences:
            _require(type(occurrence) is LiftOccurrence
                     and type(occurrence.row_id) is int
                     and occurrence.coefficient in (-1, 1),
                     "lift occurrence is malformed")
            digest.update(occurrence.row_id.to_bytes(4, "little"))
            digest.update(b"+" if occurrence.coefficient == 1 else b"-")
        digest.update(b"\xff")
    return digest.hexdigest()


def signed_lift_certificate(
    atoms: tuple[tuple[int, ...], ...] | None = None,
) -> SignedLiftCertificate:
    if atoms is None:
        primary_atoms = load_primary_atoms()
    else:
        _require(type(atoms) is tuple,
                 "signed-lift atom override must be an exact bounded tuple")
        primary_atoms = _trusted_atom_table(atoms, "signed-lift atom override")
    _require(primary_atoms == load_primary_atoms(),
             "signed-lift construction requires the pinned atom table")
    gadgets, *_ = build_universe(2, cap=2)
    variants = signed_variant_basis(gadgets)
    row_by_key = _variant_rows_by_key(variants)
    lifts: list[LiftedAtom] = []
    total_work = 0
    for atom_index, atom in enumerate(primary_atoms):
        equations, descriptors, variable_count = _atom_sign_system(atom, gadgets)
        solution, work, contradiction = _solve_affine_sign_system(
            equations, variable_count
        )
        total_work += work
        _require(total_work <= MAX_TOTAL_SIGN_ROW_XORS,
                 "aggregate signed-lift elimination cap exceeded")
        _require(solution is not None and contradiction is None,
                 "one atom has a certified signing obstruction")
        occurrences: list[LiftOccurrence] = []
        for slot, gadget_index in enumerate(atom):
            pattern = 0
            pattern_offset = 0
            overall_bit: int | None = None
            for variable_index, descriptor in enumerate(descriptors):
                kind, descriptor_slot, _ = descriptor
                if descriptor_slot != slot:
                    continue
                bit = (solution >> variable_index) & 1
                if kind == "overall":
                    overall_bit = bit
                else:
                    pattern |= bit << pattern_offset
                    pattern_offset += 1
            _require(overall_bit is not None
                     and pattern_offset == _variant_bit_count(gadgets[gadget_index]),
                     "signed-lift variable projection is incomplete")
            occurrences.append(LiftOccurrence(
                row_by_key[(gadget_index, pattern)],
                -1 if overall_bit else 1,
            ))
        lifts.append(LiftedAtom(
            atom_index, tuple(occurrences), variable_count, len(equations), work
        ))
    payload_hash = _lift_payload_hash(lifts, total_work)
    return SignedLiftCertificate(variants, tuple(lifts), payload_hash, total_work)


def verify_signed_lift_certificate(
    certificate: SignedLiftCertificate,
) -> dict[str, object]:
    """Verify one globally defined integral complex and its mod-two collapse."""

    certificate = _trusted_signed_lift_certificate(certificate)
    atoms = load_primary_atoms()
    gadgets, *_ = build_universe(2, cap=2)
    expected_variants = signed_variant_basis(gadgets)
    _require(certificate.variants == expected_variants,
             "signed-variant identity table is not the canonical ambient basis")
    _require(len(certificate.lifted_atoms) == len(atoms),
             "signed-lift certificate lacks full atom coverage")
    _require(_lift_payload_hash(
        certificate.lifted_atoms, certificate.total_row_xors
    )
             == certificate.payload_sha256,
             "signed-lift payload hash is incorrect")
    variant_tensors = tuple(
        _variant_tensor(gadgets[variant.gadget_index], variant.pattern)
        for variant in certificate.variants
    )
    used: set[int] = set()
    nonzeros = 0
    total_work = 0
    weight_counts = {3: 0, 4: 0}
    for atom_index, (atom, lift) in enumerate(zip(atoms, certificate.lifted_atoms)):
        _require(lift.atom_index == atom_index
                 and len(lift.occurrences) == len(atom),
                 "lifted atom schema is malformed")
        _require(lift.sign_variables <= MAX_SIGN_VARIABLES_PER_ATOM
                 and lift.sign_equations <= MAX_SIGN_EQUATIONS_PER_ATOM
                 and lift.row_xors <= MAX_SIGN_ROW_XORS_PER_ATOM,
                 "lifted atom exceeds the declared signing cap")
        equations, descriptors, variable_count = _atom_sign_system(atom, gadgets)
        solution, recomputed_work, contradiction = _solve_affine_sign_system(
            equations, variable_count
        )
        _require(solution is not None and contradiction is None
                 and lift.sign_variables == variable_count
                 and lift.sign_equations == len(equations)
                 and lift.row_xors == recomputed_work,
                 "lifted atom work/system metadata differs from recomputation")
        total_work += lift.row_xors
        residual = [0] * TENSOR_MODULE_DIMENSION
        collapsed = 0
        for slot, (expected_gadget, occurrence) in enumerate(
            zip(atom, lift.occurrences)
        ):
            variant = certificate.variants[occurrence.row_id]
            _require(variant.gadget_index == expected_gadget,
                     "variant identity does not collapse to its GF(2) gadget")
            expected_pattern = 0
            expected_offset = 0
            expected_overall: int | None = None
            for variable_index, descriptor in enumerate(descriptors):
                kind, descriptor_slot, _ = descriptor
                if descriptor_slot != slot:
                    continue
                bit = (solution >> variable_index) & 1
                if kind == "overall":
                    expected_overall = bit
                else:
                    expected_pattern |= bit << expected_offset
                    expected_offset += 1
            _require(expected_overall is not None
                     and expected_offset == _variant_bit_count(
                         gadgets[expected_gadget]
                     )
                     and variant.pattern == expected_pattern
                     and occurrence.coefficient
                     == (-1 if expected_overall else 1),
                     "lift occurrence differs from deterministic sign elimination")
            collapsed ^= 1 << variant.gadget_index
            tensor = variant_tensors[occurrence.row_id]
            for coordinate, value in enumerate(tensor):
                residual[coordinate] += occurrence.coefficient * value
            used.add(occurrence.row_id)
            nonzeros += 1
        _require(collapsed == _boundary(atom),
                 "signed atom does not recover its pinned GF(2) boundary")
        _require(all(value == 0 for value in residual),
                 "epsilon_Z is nonzero on a signed atom")
        weight_counts[len(atom)] += 1
    _require(total_work == certificate.total_row_xors
             and total_work <= MAX_TOTAL_SIGN_ROW_XORS,
             "signed-lift aggregate work accounting is false")
    _require(weight_counts == {3: WEIGHT3_ATOM_COUNT, 4: WEIGHT4_ATOM_COUNT},
             "signed-lift weight coverage changed")

    dimensions = {
        "ambient_rows": len(certificate.variants),
        "used_rows": len(used),
        "columns": len(certificate.lifted_atoms),
        "nonzeros": nonzeros,
    }
    _require(dimensions == {
        "ambient_rows": 4_096,
        "used_rows": 3_291,
        "columns": 34_500,
        "nonzeros": 135_000,
    }, "fixed signed boundary dimensions changed")
    algebra_admitted = (
        dimensions["ambient_rows"] <= INTEGER_ALGEBRA_MAX_ROWS
        and dimensions["columns"] <= INTEGER_ALGEBRA_MAX_COLUMNS
        and dimensions["nonzeros"] <= INTEGER_ALGEBRA_MAX_NONZEROS
    )
    _require(not algebra_admitted,
             "integer algebra unexpectedly entered an unimplemented exact path")
    return {
        "signing_model": (
            "per occurrence: one overall sign plus gauge-fixed signs on each "
            "non-first side-support coordinate"
        ),
        "common_integer_complex": True,
        "ambient_variant_basis": "all 4,096 canonical (gadget, pattern) rows",
        "epsilon_Z_is_one_global_row_map": True,
        "mod2_projection": "forget pattern and sign, retain gadget index",
        "all_atom_lifts": True,
        "epsilon_Z_zero_for_every_lifted_atom": True,
        "mod2_recovers_every_pinned_boundary": True,
        "weight_coverage": {"3": weight_counts[3], "4": weight_counts[4]},
        "dimensions": dimensions,
        "payload_sha256": certificate.payload_sha256,
        "signing_caps": {
            "maximum_variables_per_atom": MAX_SIGN_VARIABLES_PER_ATOM,
            "maximum_equations_per_atom": MAX_SIGN_EQUATIONS_PER_ATOM,
            "maximum_row_xors_per_atom": MAX_SIGN_ROW_XORS_PER_ATOM,
            "maximum_total_row_xors": MAX_TOTAL_SIGN_ROW_XORS,
            "actual_total_row_xors": total_work,
        },
        "integer_algebra_cap": {
            "maximum_rows": INTEGER_ALGEBRA_MAX_ROWS,
            "maximum_columns": INTEGER_ALGEBRA_MAX_COLUMNS,
            "maximum_nonzeros": INTEGER_ALGEBRA_MAX_NONZEROS,
            "admitted": algebra_admitted,
            "binding_dimensions": ["columns"],
        },
        "saturated_kernel_computed": False,
        "cokernel_or_torsion_computed": False,
        "terminal": "EXP_INCONCLUSIVE",
        "row_remains_open": "RR-P7-SIGNED-INTEGRAL-KERNELS/FIXED-PRESENTATION",
        "partial_liftability_unsigned_experiment": False,
    }


def integral_coverage_ledger(report: dict[str, object]) -> list[dict[str, object]]:
    cap = report["integer_algebra_cap"]
    return [{
        "row_id": "RR-P7-SIGNED-INTEGRAL-KERNELS/FIXED-PRESENTATION",
        "universe_id": "RR-P7-SIGNED-INTEGRAL-KERNELS/FIXED-PRESENTATION-UNIVERSE",
        "branch_id": "ALL-ATOM-LIFTS",
        "disposition": "exact-positive",
        "cap": None,
        "evidence": "34,500 deterministic signed-variant lift certificates",
        "unexplored": [],
    }, {
        "row_id": "RR-P7-SIGNED-INTEGRAL-KERNELS/FIXED-PRESENTATION",
        "universe_id": "RR-P7-SIGNED-INTEGRAL-KERNELS/FIXED-PRESENTATION-UNIVERSE",
        "branch_id": "INTEGER-ZERO",
        "disposition": "exact-positive",
        "cap": None,
        "evidence": "epsilon_Z checked coefficientwise on all 34,500 columns",
        "unexplored": [],
    }, {
        "row_id": "RR-P7-SIGNED-INTEGRAL-KERNELS/FIXED-PRESENTATION",
        "universe_id": "RR-P7-SIGNED-INTEGRAL-KERNELS/FIXED-PRESENTATION-UNIVERSE",
        "branch_id": "SATURATED-KERNEL",
        "disposition": "capped-inconclusive",
        "cap": cap,
        "evidence": "preflight rejects the 34,500-column matrix before exact algebra",
        "unexplored": ["saturated integer kernel basis"],
    }, {
        "row_id": "RR-P7-SIGNED-INTEGRAL-KERNELS/FIXED-PRESENTATION",
        "universe_id": "RR-P7-SIGNED-INTEGRAL-KERNELS/FIXED-PRESENTATION-UNIVERSE",
        "branch_id": "COKERNEL-TORSION",
        "disposition": "capped-inconclusive",
        "cap": cap,
        "evidence": "Smith/cokernel stage is downstream of the same failed preflight",
        "unexplored": ["cokernel free rank", "Smith factors", "torsion"],
    }]


def run_all_certificates() -> dict[str, object]:
    transition = verify_transition_bundle(transition_bundle())
    integral = verify_signed_lift_certificate(signed_lift_certificate())
    return {
        "schema_version": 1,
        "deliverable_id": "P5A-TRANSITION-PRESENTATION",
        "phase": 3,
        "implementation_state": "round_1_repairs_implemented_pending_rereview",
        "review_state": "not_clear_round_1_findings_open",
        "scope": SCOPE,
        "theorem_tag": TRANSITION_THEOREM_TAG,
        "bundle": transition,
        "tier_1": {
            "acting_group": "S = ker(epsilon), not the ambient gadget module",
            "pair_groupoid": True,
            "faithfulness_from_complete_kernel_basis": True,
            "closed_zero_boundary_words_reduce_to_identity": True,
            "one_categorical_isotropy": "trivial",
        },
        "tier_2": {
            "model": "relation-cell inclusion i: K=ker(partial) -> A",
            "strict_picard_groupoid": True,
            "degree_two_module": "K with the independent R3 basis",
            "degree_one_module": "A = GF(2)^34500 atom words modulo R1/R2",
            "relation_cell_module_dimension": transition[
                "relation_cell_module_dimension"
            ],
            "inclusion_rank": transition["relation_cell_inclusion_rank"],
            "homology_h1_dimension": transition[
                "one_cell_quotient_dimension"
            ],
            "homology_h2_dimension": transition[
                "relation_cell_inclusion_kernel_dimension"
            ],
            "picard_groupoid_pi0_dimension": transition[
                "one_cell_quotient_dimension"
            ],
            "picard_groupoid_pi1_dimension": transition[
                "relation_cell_inclusion_kernel_dimension"
            ],
            "classifying_two_type_pi1_dimension": transition[
                "one_cell_quotient_dimension"
            ],
            "classifying_two_type_pi2_dimension": transition[
                "relation_cell_inclusion_kernel_dimension"
            ],
            "relation_cell_module_survives_as_homotopy": False,
        },
        "cost_coboundary": {
            "formula": "c(path x->y) = wt(y) - wt(x) = delta(wt)",
            "closed_path_cost": 0,
            "pinned_path_total": -1,
            "pinned_path_stepwise_monotone_claimed": False,
            "neutral_toggles_source": "naive only",
            "exact_distance_minimum_claimed": False,
        },
        "integral_attempt": integral,
        "integral_coverage_ledger": integral_coverage_ledger(integral),
        "checker_is_proof": False,
    }


def main() -> None:
    report = run_all_certificates()
    print(json.dumps(report, sort_keys=True, separators=(",", ":")))
    print("TRANSITION PRESENTATION CERTIFICATES PASS")


if __name__ == "__main__":
    main()


__all__ = [
    "LiftOccurrence", "LiftedAtom", "SignedLiftCertificate", "SignedVariant",
    "TransitionBundle", "TransitionVerificationError", "integral_coverage_ledger",
    "load_primary_atoms", "run_all_certificates", "signed_lift_certificate",
    "signed_variant_basis", "transition_bundle", "verify_signed_lift_certificate",
    "verify_transition_bundle", "weight3_atom_word_for_boundary",
]
