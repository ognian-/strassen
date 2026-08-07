"""Complete higher relations for the fixed 34,500-atom GF(2) presentation.

Each persisted short move is an atom.  Its boundary is its nonzero toggle
vector in the 1,000-coordinate gadget module, and applying the gadget-to-tensor
map gives zero.  The kernel of this atom-to-gadget boundary is encoded by 936
pivot atoms and one reconstruction mask for each of 33,564 nonpivot atoms.

This is the higher relation module of this declared finite presentation.  It is
not asserted to be minimal, universal, or a free resolution of another object.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from functools import lru_cache
from hashlib import sha256
import json
from pathlib import Path
from stat import S_ISREG
from typing import Sequence

from gadget_universe import build_universe


GADGET_MODULE_DIMENSION = 1000
TENSOR_MODULE_DIMENSION = 64
MOVE_ATOM_COUNT = 34_500
WEIGHT3_ATOM_COUNT = 3_000
WEIGHT4_ATOM_COUNT = 31_500
ATOM_BOUNDARY_RANK = 936
HIGHER_RELATION_NULLITY = MOVE_ATOM_COUNT - ATOM_BOUNDARY_RANK
MAX_PERSISTED_MOVE_BYTES = 2_000_000
PERSISTED_MOVES_SHA256 = (
    "13e39fdf323a4a70b491e63378841f6660f521156450a78e73dd1dc0d14e955d"
)
PRESENTATION_SCOPE = (
    "higher_relation_module_of_the_fixed_U2_GF2_short_move_presentation"
)
_CERTIFICATE_CONSTRUCTION_SEAL = object()


class SecondarySyzygyError(ValueError):
    """The fixed higher-relation presentation or certificate is invalid."""


def _fixture_path() -> Path:
    return Path(__file__).resolve().with_name("u2_syzygies_w4.json")


def _load_atoms(path: Path) -> tuple[tuple[int, ...], ...]:
    if not isinstance(path, Path):
        raise SecondarySyzygyError("persisted move fixture is missing")
    try:
        file_status = path.stat()
    except OSError as exc:
        raise SecondarySyzygyError("persisted move fixture is missing") from exc
    if not S_ISREG(file_status.st_mode):
        raise SecondarySyzygyError("persisted move fixture is not a regular file")
    if file_status.st_size > MAX_PERSISTED_MOVE_BYTES:
        raise SecondarySyzygyError("persisted move fixture exceeds its hard byte ceiling")
    try:
        raw_bytes = path.read_bytes()
    except OSError as exc:
        raise SecondarySyzygyError("persisted move fixture could not be read") from exc
    if len(raw_bytes) > MAX_PERSISTED_MOVE_BYTES:
        raise SecondarySyzygyError("persisted move fixture exceeds its hard byte ceiling")
    if sha256(raw_bytes).hexdigest() != PERSISTED_MOVES_SHA256:
        raise SecondarySyzygyError("persisted move fixture hash is not the registered fixture")
    try:
        document = json.loads(raw_bytes)
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise SecondarySyzygyError("persisted move fixture is not valid JSON") from exc
    if not isinstance(document, dict) or set(document) != {"3", "4"}:
        raise SecondarySyzygyError("persisted move fixture requires exactly weights 3 and 4")
    groups = []
    for weight, expected_count in ((3, WEIGHT3_ATOM_COUNT), (4, WEIGHT4_ATOM_COUNT)):
        values = document[str(weight)]
        if not isinstance(values, list) or len(values) != expected_count:
            raise SecondarySyzygyError("persisted move weight count is incorrect")
        normalized = []
        for support in values:
            if (not isinstance(support, list) or len(support) != weight
                    or any(not isinstance(index, int) or isinstance(index, bool)
                           or not 0 <= index < GADGET_MODULE_DIMENSION
                           for index in support)
                    or tuple(sorted(set(support))) != tuple(support)):
                raise SecondarySyzygyError("persisted move support is malformed")
            normalized.append(tuple(support))
        if normalized != sorted(normalized):
            raise SecondarySyzygyError("persisted move supports are not deterministic")
        groups.extend(normalized)
    atoms = tuple(groups)
    if len(atoms) != MOVE_ATOM_COUNT or len(set(atoms)) != MOVE_ATOM_COUNT:
        raise SecondarySyzygyError("persisted move atom list is incomplete or duplicated")
    return atoms


def _boundary(support: Sequence[int]) -> int:
    value = 0
    for coordinate in support:
        value ^= 1 << coordinate
    return value


def _payload_hash(
    pivots: Sequence[int],
    nonpivots: Sequence[int],
    reconstructions: Sequence[int],
) -> str:
    digest = sha256()
    digest.update(b"P4-U2-higher-relations-v1\0")
    width = (ATOM_BOUNDARY_RANK + 7) // 8
    for index in pivots:
        digest.update(index.to_bytes(4, "little"))
    digest.update(b"\xff")
    for index, mask in zip(nonpivots, reconstructions):
        digest.update(index.to_bytes(4, "little"))
        digest.update(mask.to_bytes(width, "little"))
    return digest.hexdigest()


def _construct_compact_kernel(
    boundaries: Sequence[int],
) -> tuple[tuple[int, ...], tuple[int, ...], tuple[int, ...]]:
    """Column elimination retaining pivot-boundary reconstruction coordinates."""

    echelon: dict[int, tuple[int, int]] = {}
    pivots: list[int] = []
    nonpivots: list[int] = []
    reconstructions: list[int] = []
    for atom_index, boundary in enumerate(boundaries):
        residual = boundary
        pivot_coordinates = 0
        while residual:
            highest = residual.bit_length() - 1
            if highest not in echelon:
                pivot_position = len(pivots)
                pivots.append(atom_index)
                echelon[highest] = (
                    residual,
                    pivot_coordinates ^ (1 << pivot_position),
                )
                break
            echelon_boundary, echelon_coordinates = echelon[highest]
            residual ^= echelon_boundary
            pivot_coordinates ^= echelon_coordinates
        else:
            nonpivots.append(atom_index)
            reconstructions.append(pivot_coordinates)
    return tuple(pivots), tuple(nonpivots), tuple(reconstructions)


def _independent_gf2_rank(vectors: Sequence[int]) -> int:
    """Independent low-pivot elimination used only by the verifier."""

    rows = list(vectors)
    rank_value = 0
    coordinate = 0
    while coordinate < GADGET_MODULE_DIMENSION and rank_value < len(rows):
        pivot = next((row for row in range(rank_value, len(rows))
                      if (rows[row] >> coordinate) & 1), None)
        if pivot is None:
            coordinate += 1
            continue
        rows[rank_value], rows[pivot] = rows[pivot], rows[rank_value]
        for row in range(rank_value + 1, len(rows)):
            if (rows[row] >> coordinate) & 1:
                rows[row] ^= rows[rank_value]
        rank_value += 1
        coordinate += 1
    return rank_value


def _xor_selected(values: Sequence[int], selection: int) -> int:
    output = 0
    remaining = selection
    while remaining:
        bit = remaining & -remaining
        output ^= values[bit.bit_length() - 1]
        remaining ^= bit
    return output


@dataclass(frozen=True)
class HigherRelationVerification:
    atom_count: int
    gadget_dimension: int
    tensor_dimension: int
    boundary_rank: int
    nullity: int
    every_atom_boundary_nonzero: bool
    every_atom_tensor_evaluation_zero: bool
    pivot_boundaries_independent: bool
    every_nonpivot_reconstructed: bool
    kernel_basis_independent: bool
    kernel_basis_spans: bool

    @property
    def valid(self) -> bool:
        return all((
            self.atom_count == MOVE_ATOM_COUNT,
            self.gadget_dimension == GADGET_MODULE_DIMENSION,
            self.tensor_dimension == TENSOR_MODULE_DIMENSION,
            self.boundary_rank == ATOM_BOUNDARY_RANK,
            self.nullity == HIGHER_RELATION_NULLITY,
            self.every_atom_boundary_nonzero,
            self.every_atom_tensor_evaluation_zero,
            self.pivot_boundaries_independent,
            self.every_nonpivot_reconstructed,
            self.kernel_basis_independent,
            self.kernel_basis_spans,
        ))


@dataclass(frozen=True)
class HigherRelationCertificate:
    atom_supports: tuple[tuple[int, ...], ...]
    pivot_atom_indices: tuple[int, ...]
    nonpivot_atom_indices: tuple[int, ...]
    nonpivot_reconstruction_masks: tuple[int, ...]
    boundary_rank: int
    nullity: int
    fixture_sha256: str
    compact_payload_sha256: str
    _construction_seal: object = field(init=False, repr=False, compare=False)

    def __post_init__(self) -> None:
        object.__setattr__(self, "_construction_seal", _CERTIFICATE_CONSTRUCTION_SEAL)
        verification = verify_higher_relation_certificate(self)
        if not verification.valid:
            raise SecondarySyzygyError("higher-relation certificate failed verification")

    @property
    def scope(self) -> str:
        return PRESENTATION_SCOPE

    def kernel_vector_atoms(self, nonpivot_position: int) -> tuple[int, ...]:
        if (not isinstance(nonpivot_position, int) or isinstance(nonpivot_position, bool)
                or not 0 <= nonpivot_position < len(self.nonpivot_atom_indices)):
            raise SecondarySyzygyError("kernel basis position is out of range")
        mask = self.nonpivot_reconstruction_masks[nonpivot_position]
        support = [self.nonpivot_atom_indices[nonpivot_position]]
        remaining = mask
        while remaining:
            bit = remaining & -remaining
            support.append(self.pivot_atom_indices[bit.bit_length() - 1])
            remaining ^= bit
        return tuple(sorted(support))

    def to_data(self, *, include_reconstructions: bool = False) -> dict[str, object]:
        data: dict[str, object] = {
            "kind": "compact_complete_atom_to_gadget_kernel_certificate",
            "scope": self.scope,
            "coefficient_field": "GF(2)",
            "atom_count": len(self.atom_supports),
            "gadget_module_dimension": GADGET_MODULE_DIMENSION,
            "tensor_module_dimension": TENSOR_MODULE_DIMENSION,
            "pivot_atom_count": len(self.pivot_atom_indices),
            "nonpivot_atom_count": len(self.nonpivot_atom_indices),
            "boundary_rank": self.boundary_rank,
            "kernel_nullity": self.nullity,
            "fixture_sha256": self.fixture_sha256,
            "compact_payload_sha256": self.compact_payload_sha256,
            "kernel_vector_form": "one unique nonpivot atom plus pivot atoms",
            "minimal_resolution_claimed": False,
            "universal_second_syzygy_claimed": False,
        }
        if include_reconstructions:
            data["pivot_atom_indices"] = list(self.pivot_atom_indices)
            data["nonpivot_reconstructions_hex"] = [
                {"atom": atom, "pivot_mask": format(mask, "x")}
                for atom, mask in zip(
                    self.nonpivot_atom_indices, self.nonpivot_reconstruction_masks
                )
            ]
        return data


def _strict_certificate_schema(
    certificate: HigherRelationCertificate,
) -> tuple[
    tuple[tuple[int, ...], ...], tuple[int, ...], tuple[int, ...], tuple[int, ...]
]:
    """Validate every compact field before hashing or GF(2) arithmetic."""

    if type(certificate) is not HigherRelationCertificate:
        raise SecondarySyzygyError(
            "higher-relation verifier requires the exact certificate type"
        )
    try:
        atoms = certificate.atom_supports
        pivots = certificate.pivot_atom_indices
        nonpivots = certificate.nonpivot_atom_indices
        reconstructions = certificate.nonpivot_reconstruction_masks
        boundary_rank = certificate.boundary_rank
        nullity = certificate.nullity
        fixture_hash = certificate.fixture_sha256
        payload_hash = certificate.compact_payload_sha256
        construction_seal = certificate._construction_seal
    except AttributeError as exc:
        raise SecondarySyzygyError("higher-relation certificate fields are missing") from exc
    hashes = (fixture_hash, payload_hash)
    if (type(atoms) is not tuple
            or any(type(support) is not tuple for support in atoms)
            or type(pivots) is not tuple
            or type(nonpivots) is not tuple
            or type(reconstructions) is not tuple
            or construction_seal is not _CERTIFICATE_CONSTRUCTION_SEAL
            or not isinstance(boundary_rank, int) or isinstance(boundary_rank, bool)
            or not isinstance(nullity, int) or isinstance(nullity, bool)
            or any(type(value) is not str or len(value) != 64
                   or any(character not in "0123456789abcdef" for character in value)
                   for value in hashes)):
        raise SecondarySyzygyError("higher-relation certificate schema is malformed")
    if (len(atoms) != MOVE_ATOM_COUNT
            or len(pivots) != ATOM_BOUNDARY_RANK
            or len(nonpivots) != HIGHER_RELATION_NULLITY
            or len(reconstructions) != HIGHER_RELATION_NULLITY):
        raise SecondarySyzygyError("higher-relation certificate field lengths are invalid")
    if any(
        len(support) not in (3, 4)
        or any(not isinstance(index, int) or isinstance(index, bool)
               or not 0 <= index < GADGET_MODULE_DIMENSION for index in support)
        for support in atoms
    ):
        raise SecondarySyzygyError("higher-relation atom support is malformed")
    if (any(not isinstance(index, int) or isinstance(index, bool)
            or not 0 <= index < MOVE_ATOM_COUNT for index in pivots + nonpivots)
            or any(not isinstance(mask, int) or isinstance(mask, bool) or mask < 0
                   or mask.bit_length() > ATOM_BOUNDARY_RANK
                   for mask in reconstructions)):
        raise SecondarySyzygyError("higher-relation compact index schema is malformed")
    return atoms, pivots, nonpivots, reconstructions


def verify_higher_relation_certificate(
    certificate: HigherRelationCertificate,
) -> HigherRelationVerification:
    """Independently verify fixture binding, hashes, and complete kernel algebra."""

    atoms, pivots, nonpivots, reconstructions = _strict_certificate_schema(certificate)
    if certificate.fixture_sha256 != PERSISTED_MOVES_SHA256:
        raise SecondarySyzygyError("higher-relation fixture hash field is incorrect")
    registered_atoms = _load_atoms(_fixture_path())
    if atoms != registered_atoms:
        raise SecondarySyzygyError(
            "higher-relation atom table is not the registered persisted fixture"
        )
    if _payload_hash(pivots, nonpivots, reconstructions) \
            != certificate.compact_payload_sha256:
        raise SecondarySyzygyError("compact higher-relation payload hash is incorrect")
    if any(tuple(sorted(set(support))) != support for support in atoms):
        raise SecondarySyzygyError("higher-relation atom support is malformed")
    if (sum(len(support) == 3 for support in atoms) != WEIGHT3_ATOM_COUNT
            or sum(len(support) == 4 for support in atoms) != WEIGHT4_ATOM_COUNT
            or len(set(atoms)) != MOVE_ATOM_COUNT):
        raise SecondarySyzygyError("higher-relation atom weight profile is incorrect")
    boundaries = tuple(_boundary(support) for support in atoms)
    every_nonzero = all(boundary != 0 for boundary in boundaries)
    _, tensor_masks, _, _, *_ = build_universe(2, cap=2)
    if len(tensor_masks) != GADGET_MODULE_DIMENSION:
        raise SecondarySyzygyError("U2 gadget universe no longer has 1,000 coordinates")
    every_evaluation_zero = True
    for support in atoms:
        evaluation = 0
        for gadget in support:
            evaluation ^= tensor_masks[gadget]
        if evaluation:
            every_evaluation_zero = False
            break
    if (len(pivots) != ATOM_BOUNDARY_RANK
            or len(nonpivots) != HIGHER_RELATION_NULLITY
            or len(reconstructions) != HIGHER_RELATION_NULLITY
            or tuple(sorted(pivots)) != pivots or tuple(sorted(nonpivots)) != nonpivots
            or set(pivots) & set(nonpivots)
            or set(pivots) | set(nonpivots) != set(range(MOVE_ATOM_COUNT))
            or any(not isinstance(mask, int) or isinstance(mask, bool) or mask < 0
                   or mask.bit_length() > len(pivots) for mask in reconstructions)):
        raise SecondarySyzygyError("pivot/nonpivot compact schema is invalid")
    pivot_boundaries = tuple(boundaries[index] for index in pivots)
    independent = _independent_gf2_rank(pivot_boundaries) == len(pivots)
    reconstructed = all(
        boundaries[atom] == _xor_selected(pivot_boundaries, mask)
        for atom, mask in zip(nonpivots, reconstructions)
    )
    dimensions_reconcile = (
        certificate.boundary_rank == len(pivots) == ATOM_BOUNDARY_RANK
        and certificate.nullity == len(nonpivots) == HIGHER_RELATION_NULLITY
        and certificate.boundary_rank + certificate.nullity == MOVE_ATOM_COUNT
    )
    # Each displayed kernel vector owns one different nonpivot coordinate and
    # otherwise uses only pivots, proving independence.  Eliminating all
    # nonpivot coordinates of any kernel vector leaves a pivot-supported kernel
    # vector, which is zero because pivot boundaries are independent.
    kernel_independent = reconstructed and len(set(nonpivots)) == len(nonpivots)
    kernel_spans = reconstructed and independent and dimensions_reconcile
    return HigherRelationVerification(
        len(atoms), GADGET_MODULE_DIMENSION, TENSOR_MODULE_DIMENSION,
        certificate.boundary_rank, certificate.nullity,
        every_nonzero, every_evaluation_zero, independent, reconstructed,
        kernel_independent, kernel_spans,
    )


@lru_cache(maxsize=1)
def higher_relation_certificate() -> HigherRelationCertificate:
    atoms = _load_atoms(_fixture_path())
    boundaries = tuple(_boundary(support) for support in atoms)
    pivots, nonpivots, reconstructions = _construct_compact_kernel(boundaries)
    if len(pivots) != ATOM_BOUNDARY_RANK or len(nonpivots) != HIGHER_RELATION_NULLITY:
        raise SecondarySyzygyError("constructed higher-relation dimensions changed")
    payload = _payload_hash(pivots, nonpivots, reconstructions)
    return HigherRelationCertificate(
        atoms, pivots, nonpivots, reconstructions,
        ATOM_BOUNDARY_RANK, HIGHER_RELATION_NULLITY,
        PERSISTED_MOVES_SHA256, payload,
    )


__all__ = [
    "ATOM_BOUNDARY_RANK", "GADGET_MODULE_DIMENSION", "HIGHER_RELATION_NULLITY",
    "HigherRelationCertificate", "HigherRelationVerification", "MOVE_ATOM_COUNT",
    "PERSISTED_MOVES_SHA256", "PRESENTATION_SCOPE", "SecondarySyzygyError",
    "TENSOR_MODULE_DIMENSION", "WEIGHT3_ATOM_COUNT", "WEIGHT4_ATOM_COUNT",
    "higher_relation_certificate", "verify_higher_relation_certificate",
]
