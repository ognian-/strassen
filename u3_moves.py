#!/usr/bin/env python3
"""Verified embedded-U2 null moves in the canonical U3 chart.

The complete embedded source family is streamed lazily: 34,500 certified U2
atoms in each of 27 explicit index corners.  The materialized catalog contains
one representative per target-group orbit together with exact signed lifts.
It is intentionally an incomplete subcatalog of the native U3 kernel.
"""

from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import dataclass
from functools import lru_cache
from hashlib import sha256
from itertools import combinations, product
import json
from types import MappingProxyType
from typing import Iterable, Iterator, Mapping, Sequence

from gadget_universe import build_universe
from transition_presentation import (
    SignedLiftCertificate,
    load_primary_atoms,
    signed_lift_certificate,
    verify_signed_lift_certificate,
)
from u3_compiler import compile_columns, support_mask
from u3_symmetry import (
    PERMUTATIONS,
    U3Symmetry,
    apply_word,
    symmetry_generators,
    symmetry_group,
)


U2_ATOM_COUNT = 34_500
U2_WEIGHT3_COUNT = 3_000
CORNER_COUNT = 27
EMBEDDED_SOURCE_COUNT = U2_ATOM_COUNT * CORNER_COUNT
# Different declared corners can contain the same move when one or two matrix
# directions use only a single index.  This is the exact count after that
# required deduplication.
UNIQUE_EMBEDDED_MOVE_COUNT = 858_600
EMBEDDED_CATALOG_SHA256 = (
    "dafe2664db5ecd1c5733bf5d6ae67106e978e521a6c74f558cbc40e0c71b78b2"
)
BASE_CORNER = ((0, 1), (0, 1), (0, 1))


class U3MoveError(ValueError):
    """Raised when an embedded move or its signed lift is malformed."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise U3MoveError(message)


def _canonical_json(value: object) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":")).encode("ascii")


@lru_cache(maxsize=1)
def _atoms() -> tuple[tuple[int, ...], ...]:
    atoms = load_primary_atoms()
    _require(len(atoms) == U2_ATOM_COUNT, "certified U2 atom count changed")
    return atoms


@lru_cache(maxsize=1)
def _u2_gadgets() -> tuple[tuple[frozenset[tuple[int, int]], ...], ...]:
    gadgets, *_ = build_universe(2, cap=2)
    return tuple(gadgets)


@lru_cache(maxsize=1)
def corners() -> tuple[
    tuple[tuple[int, int], tuple[int, int], tuple[int, int]], ...
]:
    pairs = tuple(combinations(range(3), 2))
    output = tuple(product(pairs, repeat=3))
    _require(len(output) == CORNER_COUNT and output[0] == BASE_CORNER,
             "explicit U3 corner ordering changed")
    return output  # type: ignore[return-value]


@lru_cache(maxsize=1)
def _u3_key_to_index() -> Mapping[tuple[int, int, int], int]:
    output = {record.factor_support_masks: record.index for record in compile_columns()}
    _require(len(output) == 91_125, "U3 support-key dictionary is not injective")
    return MappingProxyType(output)


def _map_u2_entry(
    factor: int,
    coordinate: tuple[int, int],
    corner: tuple[tuple[int, int], tuple[int, int], tuple[int, int]],
) -> tuple[int, int]:
    i_values, j_values, k_values = corner
    if factor == 0:
        return i_values[coordinate[0]], j_values[coordinate[1]]
    if factor == 1:
        return j_values[coordinate[0]], k_values[coordinate[1]]
    _require(factor == 2, "factor must be A, B, or C")
    return i_values[coordinate[0]], k_values[coordinate[1]]


@lru_cache(maxsize=27)
def corner_embedding(
    corner: tuple[tuple[int, int], tuple[int, int], tuple[int, int]],
) -> tuple[int, ...]:
    """Map all 1,000 canonical U2 columns into one explicit U3 corner."""

    _require(corner in corners(), "unknown explicit 2x2x2 index corner")
    u2_gadgets = _u2_gadgets()
    key_to_index = _u3_key_to_index()
    output = []
    for gadget in u2_gadgets:
        supports = tuple(support_mask(
            _map_u2_entry(factor, coordinate, corner) for coordinate in side
        ) for factor, side in enumerate(gadget))
        output.append(key_to_index[supports])
    _require(len(output) == len(set(output)) == 1_000,
             "corner embedding is not injective")
    return tuple(output)


@dataclass(frozen=True, slots=True)
class SignedMoveTerm:
    """One gauge-fixed signed rank-one term in an embedded integral null word."""

    column_index: int
    factor_negative_masks: tuple[int, int, int]
    coefficient: int

    def __post_init__(self) -> None:
        _require(type(self.column_index) is int and 0 <= self.column_index < 91_125,
                 "signed move term has an invalid column")
        _require(type(self.factor_negative_masks) is tuple
                 and len(self.factor_negative_masks) == 3
                 and all(type(mask) is int and 0 <= mask < (1 << 9)
                         for mask in self.factor_negative_masks),
                 "signed move term has malformed entry-sign masks")
        _require(self.coefficient in (-1, 1),
                 "signed move term coefficient must be plus or minus one")


@dataclass(frozen=True, slots=True)
class EmbeddedNullMove:
    """One exact embedded move, normally an orbit representative."""

    source_corner: tuple[tuple[int, int], tuple[int, int], tuple[int, int]]
    source_atom_index: int
    columns: tuple[int, ...]
    signed_terms: tuple[SignedMoveTerm, ...]
    base_source_class_size: int = 0
    full_target_orbit_size: int = 0
    native_u3_complete: bool = False

    def __post_init__(self) -> None:
        _require(self.source_corner in corners(), "move has an unknown source corner")
        _require(type(self.source_atom_index) is int
                 and 0 <= self.source_atom_index < U2_ATOM_COUNT,
                 "move has an invalid source atom")
        expected_weight = 3 if self.source_atom_index < U2_WEIGHT3_COUNT else 4
        _require(type(self.columns) is tuple
                 and self.columns == tuple(sorted(set(self.columns)))
                 and len(self.columns) == expected_weight,
                 "move columns are not a canonical atom-sized set")
        _require(type(self.signed_terms) is tuple
                 and (not self.signed_terms
                      or tuple(term.column_index for term in self.signed_terms)
                      == self.columns),
                 "signed move terms do not follow the canonical columns")
        _require(type(self.base_source_class_size) is int
                 and self.base_source_class_size >= 0,
                 "base source-class size is invalid")
        _require(type(self.full_target_orbit_size) is int
                 and self.full_target_orbit_size >= 0
                 and (self.full_target_orbit_size == 0
                      or 1_296 % self.full_target_orbit_size == 0)
                 and ((self.base_source_class_size == 0)
                      == (self.full_target_orbit_size == 0)),
                 "full target orbit size is invalid")
        _require(self.native_u3_complete is False,
                 "embedded catalog must not claim native U3 completeness")


@dataclass(frozen=True, slots=True)
class NullMoveCatalog:
    """Compact exact orbit table for the complete embedded source family."""

    representatives: tuple[EmbeddedNullMove, ...]
    embedded_source_count: int
    unique_embedded_move_count: int
    corner_count: int
    source_atom_count: int
    representative_count: int
    orbit_cardinality_sum: int
    payload_sha256: str
    embedded_source_complete: bool = True
    native_u3_kernel_complete: bool = False

    def __post_init__(self) -> None:
        _require(type(self.representatives) is tuple
                 and all(type(move) is EmbeddedNullMove
                         for move in self.representatives),
                 "null-move representatives are malformed")
        _require(self.embedded_source_count == EMBEDDED_SOURCE_COUNT
                 and self.unique_embedded_move_count == UNIQUE_EMBEDDED_MOVE_COUNT
                 and self.corner_count == CORNER_COUNT
                 and self.source_atom_count == U2_ATOM_COUNT,
                 "null-move source cardinalities changed")
        _require(self.representative_count == len(self.representatives)
                 and all(move.full_target_orbit_size > 0
                         for move in self.representatives)
                 and self.orbit_cardinality_sum
                 == sum(move.full_target_orbit_size
                        for move in self.representatives),
                 "null-move orbit accounting is malformed")
        _require(self.orbit_cardinality_sum == self.unique_embedded_move_count,
                 "null-move orbits do not cover the deduplicated embedded source")
        _require(type(self.payload_sha256) is str and len(self.payload_sha256) == 64
                 and all(character in "0123456789abcdef"
                         for character in self.payload_sha256),
                 "null-move catalog digest is malformed")
        _require(self.embedded_source_complete is True
                 and self.native_u3_kernel_complete is False,
                 "null-move completeness scope is misstated")

    def summary(self) -> dict[str, object]:
        weights = Counter(len(move.columns) for move in self.representatives)
        orbit_sizes = Counter(move.full_target_orbit_size
                              for move in self.representatives)
        return {
            "schema": "U3-EMBEDDED-U2-NULL-MOVES-V1",
            "explicit_corner_count": self.corner_count,
            "u2_source_atom_count": self.source_atom_count,
            "embedded_source_move_count": self.embedded_source_count,
            "unique_embedded_move_count": self.unique_embedded_move_count,
            "orbit_representative_count": self.representative_count,
            "representative_weight_histogram": {
                str(weight): count for weight, count in sorted(weights.items())
            },
            "full_orbit_size_histogram": {
                str(size): count for size, count in sorted(orbit_sizes.items())
            },
            "orbit_cardinality_sum": self.orbit_cardinality_sum,
            "payload_sha256": self.payload_sha256,
            "every_representative_has_exact_signed_lift": True,
            "embedded_source_complete": self.embedded_source_complete,
            "native_u3_kernel_complete": self.native_u3_kernel_complete,
        }


@lru_cache(maxsize=1)
def _signed_certificate() -> SignedLiftCertificate:
    certificate = signed_lift_certificate()
    report = verify_signed_lift_certificate(certificate)
    _require(report["all_atom_lifts"] is True
             and report["epsilon_Z_zero_for_every_lifted_atom"] is True,
             "certified U2 signed-atom coverage failed verification")
    return certificate


def _signed_terms(
    atom_index: int,
    corner: tuple[tuple[int, int], tuple[int, int], tuple[int, int]],
) -> tuple[SignedMoveTerm, ...]:
    atoms = _atoms()
    atom = atoms[atom_index]
    certificate = _signed_certificate()
    lift = certificate.lifted_atoms[atom_index]
    u2_gadgets = _u2_gadgets()
    embedding = corner_embedding(corner)
    terms: list[SignedMoveTerm] = []
    for u2_column, occurrence in zip(atom, lift.occurrences):
        variant = certificate.variants[occurrence.row_id]
        _require(variant.gadget_index == u2_column,
                 "signed U2 lift does not collapse to its source atom")
        gadget = u2_gadgets[u2_column]
        offset = 0
        negative_masks = [0, 0, 0]
        for factor, side in enumerate(gadget):
            for coordinate in sorted(side)[1:]:
                if (variant.pattern >> offset) & 1:
                    mapped = _map_u2_entry(factor, coordinate, corner)
                    negative_masks[factor] |= 1 << (mapped[0] * 3 + mapped[1])
                offset += 1
        _require(variant.pattern < (1 << offset),
                 "signed variant has excess pattern bits")
        terms.append(SignedMoveTerm(
            embedding[u2_column], tuple(negative_masks), occurrence.coefficient
        ))
    return tuple(sorted(terms, key=lambda term: term.column_index))


def embedded_move(
    corner: tuple[tuple[int, int], tuple[int, int], tuple[int, int]],
    atom_index: int,
    *,
    include_signed: bool = True,
) -> EmbeddedNullMove:
    """Construct one exact source move without materializing the full family."""

    _require(corner in corners(), "unknown explicit U3 corner")
    atoms = _atoms()
    _require(type(atom_index) is int and 0 <= atom_index < len(atoms),
             "source atom index is outside the certified U2 table")
    embedding = corner_embedding(corner)
    columns = tuple(sorted(embedding[index] for index in atoms[atom_index]))
    terms = _signed_terms(atom_index, corner) if include_signed else ()
    return EmbeddedNullMove(corner, atom_index, columns, terms)


def iter_embedded_moves(*, include_signed: bool = False) -> Iterator[EmbeddedNullMove]:
    """Lazily stream all 931,500 embedded source moves in canonical order."""

    for corner in corners():
        for atom_index in range(U2_ATOM_COUNT):
            yield embedded_move(corner, atom_index, include_signed=include_signed)


def _direction_supports(
    columns: Sequence[int],
) -> tuple[frozenset[int], frozenset[int], frozenset[int]]:
    """Recover the used I, J, K values from concrete U3 factor supports."""

    records = compile_columns()
    values = [set(), set(), set()]
    for column in columns:
        _require(type(column) is int and 0 <= column < len(records),
                 "move contains an invalid U3 column")
        a, b, c = records[column].factor_supports
        values[0].update(row for row, _ in a)
        values[0].update(row for row, _ in c)
        values[1].update(column_value for _, column_value in a)
        values[1].update(row for row, _ in b)
        values[2].update(column_value for _, column_value in b)
        values[2].update(column_value for _, column_value in c)
    output = tuple(frozenset(axis) for axis in values)
    _require(all(1 <= len(axis) <= 2 for axis in output),
             "move is not contained in a support-at-most-two index corner")
    return output  # type: ignore[return-value]


def _declared_corner_contains(
    columns: Sequence[int],
    corner: tuple[tuple[int, int], tuple[int, int], tuple[int, int]],
) -> bool:
    return all(used <= set(pair)
               for used, pair in zip(_direction_supports(columns), corner))


@lru_cache(maxsize=1)
def base_corner_stabilizer() -> tuple[U3Symmetry, ...]:
    """Return the exact order-48 setwise stabilizer of the base index corner."""

    output = tuple(element for element in symmetry_group()
                   if all({permutation[0], permutation[1]} == {0, 1}
                          for permutation in element.value_permutations))
    _require(len(output) == 48, "base U3 corner stabilizer is not order 48")
    return output


@lru_cache(maxsize=1)
def _base_u2_actions() -> tuple[tuple[int, ...], ...]:
    embedding = corner_embedding(BASE_CORNER)
    inverse = {column: index for index, column in enumerate(embedding)}
    actions = []
    for element in base_corner_stabilizer():
        action = tuple(inverse[element.column_image(column)] for column in embedding)
        _require(len(set(action)) == 1_000,
                 "base-corner stabilizer is not bijective on its U2 chart")
        actions.append(action)
    _require(len(actions) == len(set(actions)) == 48,
             "base-corner action is not faithful of order 48")
    return tuple(actions)


@lru_cache(maxsize=None)
def _normalizing_symmetries(
    supports: tuple[frozenset[int], frozenset[int], frozenset[int]],
) -> tuple[U3Symmetry, ...]:
    """Enumerate all effective images with each used direction normalized."""

    _require(all(1 <= len(axis) <= 2 for axis in supports),
             "normalization requires one or two used values per direction")
    value_options: list[tuple[tuple[int, int, int], ...]] = []
    for axis in supports:
        ordered = tuple(sorted(axis))
        unused = tuple(value for value in range(3) if value not in axis)
        options = []
        if len(ordered) == 1:
            permutation = [0, 0, 0]
            permutation[ordered[0]] = 0
            permutation[unused[0]] = 1
            permutation[unused[1]] = 2
            options.append(tuple(permutation))
        else:
            for first_target, second_target in ((0, 1), (1, 0)):
                permutation = [0, 0, 0]
                permutation[ordered[0]] = first_target
                permutation[ordered[1]] = second_target
                permutation[unused[0]] = 2
                options.append(tuple(permutation))
        value_options.append(tuple(options))
    output = tuple(
        U3Symmetry(values, color)  # type: ignore[arg-type]
        for color in PERMUTATIONS
        for values in product(*value_options)
    )
    _require(len(output) == 6 * (1 << sum(len(axis) == 2 for axis in supports)),
             "effective embedded-move normalizer count changed")
    return output


@lru_cache(maxsize=1)
def _base_inverse_embedding() -> Mapping[int, int]:
    return MappingProxyType({
        column: index for index, column in enumerate(corner_embedding(BASE_CORNER))
    })


@lru_cache(maxsize=1)
def _atom_lookup() -> Mapping[tuple[int, ...], int]:
    atoms = _atoms()
    output = {atom: index for index, atom in enumerate(atoms)}
    _require(len(output) == U2_ATOM_COUNT, "certified U2 atom table is duplicated")
    return MappingProxyType(output)


def canonical_embedded_move(columns: Iterable[int]) -> tuple[int, ...]:
    """Canonicalize an embedded move without claiming native-kernel coverage."""

    supplied = tuple(sorted(columns))
    _require(supplied == tuple(sorted(set(supplied)))
             and len(supplied) in (3, 4),
             "embedded move must be a distinct weight-three/four word")
    supports = _direction_supports(supplied)
    canonical = min(apply_word(element, supplied)
                    for element in _normalizing_symmetries(supports))
    inverse = _base_inverse_embedding()
    _require(all(column in inverse for column in canonical),
             "normalized move did not land in the base U2 chart")
    u2_word = tuple(sorted(inverse[column] for column in canonical))
    _require(u2_word in _atom_lookup(),
             "null word is not in the certified embedded U2 atom catalog")
    return canonical


def verify_embedded_move(
    move: EmbeddedNullMove, *, verify_signed: bool = True
) -> EmbeddedNullMove:
    """Verify one GF(2) null boundary and, when requested, all integer cells."""

    _require(type(move) is EmbeddedNullMove, "move verifier requires exact type")
    records = compile_columns()
    residual = 0
    for column in move.columns:
        residual ^= records[column].expansion_mask
    _require(residual == 0, "embedded move has a nonzero 729-cell GF(2) boundary")
    _require(_declared_corner_contains(move.columns, move.source_corner),
             "embedded move support is not contained in its declared corner")
    if verify_signed:
        _require(move.signed_terms,
                 "signed verification requested for a boundary-only streamed move")
        integer_residual = [0] * 729
        by_column = {term.column_index: term for term in move.signed_terms}
        _require(set(by_column) == set(move.columns),
                 "signed move omits or adds a source column")
        for column in move.columns:
            record = records[column]
            term = by_column[column]
            _require(all(negative & ~support == 0
                         for negative, support in zip(
                             term.factor_negative_masks,
                             record.factor_support_masks,
                         )), "signed move negates an entry outside its support")
            for cell in record.box_cells:
                c_index = cell % 9
                quotient = cell // 9
                b_index = quotient % 9
                a_index = quotient // 9
                sign_parity = sum(
                    (negative >> entry) & 1
                    for negative, entry in zip(
                        term.factor_negative_masks, (a_index, b_index, c_index)
                    )
                ) & 1
                integer_residual[cell] += term.coefficient * (-1 if sign_parity else 1)
        _require(all(value == 0 for value in integer_residual),
                 "embedded signed lift has a nonzero integer tensor boundary")
    return move


@lru_cache(maxsize=1)
def _global_base_classes() -> tuple[tuple[tuple[int, ...], tuple[int, ...]], ...]:
    """Group base-corner source atoms by their full U3 orbit canonical key."""

    atoms = _atoms()
    embedding = corner_embedding(BASE_CORNER)
    by_representative: dict[tuple[int, ...], list[int]] = defaultdict(list)
    for atom_index, atom in enumerate(atoms):
        columns = tuple(sorted(embedding[column] for column in atom))
        by_representative[canonical_embedded_move(columns)].append(atom_index)
    classes = tuple((representative, tuple(indices))
                    for representative, indices in sorted(by_representative.items()))
    _require(sum(len(indices) for _, indices in classes) == U2_ATOM_COUNT,
             "global embedded classes do not partition the base source atoms")
    return classes


def _catalog_payload(representatives: Sequence[EmbeddedNullMove]) -> dict[str, object]:
    return {
        "schema": "U3-EMBEDDED-U2-NULL-MOVES-V1",
        "representatives": [{
            "source_atom_index": move.source_atom_index,
            "columns": list(move.columns),
            "signed_terms": [{
                "column": term.column_index,
                "negative_masks": list(term.factor_negative_masks),
                "coefficient": term.coefficient,
            } for term in move.signed_terms],
            "base_source_class_size": move.base_source_class_size,
            "full_orbit_size": move.full_target_orbit_size,
        } for move in representatives],
        "embedded_source_count": EMBEDDED_SOURCE_COUNT,
        "unique_embedded_move_count": UNIQUE_EMBEDDED_MOVE_COUNT,
        "native_u3_kernel_complete": False,
    }


@lru_cache(maxsize=1)
def build_null_move_catalog() -> NullMoveCatalog:
    """Build and independently verify the compact embedded-move orbit table."""

    representatives = []
    inverse = _base_inverse_embedding()
    for columns, source_indices in _global_base_classes():
        u2_representative = tuple(sorted(inverse[column] for column in columns))
        source_atom_index = _atom_lookup()[u2_representative]
        singleton_directions = sum(len(axis) == 1
                                   for axis in _direction_supports(columns))
        orbit_numerator = len(source_indices) * CORNER_COUNT
        duplicate_corner_count = 1 << singleton_directions
        _require(orbit_numerator % duplicate_corner_count == 0,
                 "embedded move source incidences do not give an integral orbit")
        orbit_size = orbit_numerator // duplicate_corner_count
        move = EmbeddedNullMove(
            BASE_CORNER,
            source_atom_index,
            columns,
            _signed_terms(source_atom_index, BASE_CORNER),
            len(source_indices),
            orbit_size,
            False,
        )
        _require(canonical_embedded_move(columns) == columns,
                 "stored embedded move is not canonical")
        verify_embedded_move(move, verify_signed=True)
        representatives.append(move)
    representatives_tuple = tuple(representatives)
    payload = _catalog_payload(representatives_tuple)
    digest = sha256(_canonical_json(payload)).hexdigest()
    _require(digest == EMBEDDED_CATALOG_SHA256,
             "embedded move-catalog payload changed")
    catalog = NullMoveCatalog(
        representatives_tuple,
        EMBEDDED_SOURCE_COUNT,
        UNIQUE_EMBEDDED_MOVE_COUNT,
        CORNER_COUNT,
        U2_ATOM_COUNT,
        len(representatives_tuple),
        sum(move.full_target_orbit_size for move in representatives_tuple),
        digest,
        True,
        False,
    )
    return verify_null_move_catalog(catalog)


def verify_full_embedded_source() -> dict[str, object]:
    """Stream and check every one of the 931,500 GF(2) boundaries."""

    records = compile_columns()
    weight_counts = Counter()
    count = 0
    for move in iter_embedded_moves(include_signed=False):
        residual = 0
        for column in move.columns:
            residual ^= records[column].expansion_mask
        _require(residual == 0,
                 "one streamed embedded source move has nonzero U3 boundary")
        _require(_declared_corner_contains(move.columns, move.source_corner),
                 "one streamed move is not contained in its declared corner")
        weight_counts[len(move.columns)] += 1
        count += 1
    _require(count == EMBEDDED_SOURCE_COUNT
             and weight_counts == Counter({3: 81_000, 4: 850_500}),
             "streamed embedded source cardinalities changed")
    base_embedding = corner_embedding(BASE_CORNER)
    shape_counts = Counter(
        tuple(len(axis) for axis in _direction_supports(
            tuple(base_embedding[column] for column in atom)
        ))
        for atom in _atoms()
    )
    unique_count = sum(
        count * CORNER_COUNT // (1 << sum(size == 1 for size in shape))
        for shape, count in shape_counts.items()
    )
    _require(unique_count == UNIQUE_EMBEDDED_MOVE_COUNT,
             "deduplicated embedded-source count changed")
    return {
        "embedded_source_move_count": count,
        "unique_embedded_move_count": unique_count,
        "weight_histogram": {str(key): value
                             for key, value in sorted(weight_counts.items())},
        "base_direction_size_histogram": {
            "".join(map(str, key)): value
            for key, value in sorted(shape_counts.items())
        },
        "all_729_coordinate_boundaries_zero": True,
        "declared_corner_containment_verified": True,
        "cross_corner_duplicates_deduplicated": True,
    }


def verify_null_move_catalog(catalog: NullMoveCatalog) -> NullMoveCatalog:
    """Replay all representative lifts and exact orbit accounting."""

    _require(type(catalog) is NullMoveCatalog,
             "catalog verifier requires the exact catalog type")
    _require(catalog.payload_sha256
             == sha256(_canonical_json(_catalog_payload(catalog.representatives))).hexdigest(),
             "null-move catalog digest differs from its payload")
    keys = set()
    for move in catalog.representatives:
        verify_embedded_move(move, verify_signed=True)
        key = canonical_embedded_move(move.columns)
        _require(key == move.columns and key not in keys,
                 "catalog representatives are noncanonical or duplicated")
        _require(all(canonical_embedded_move(apply_word(generator, move.columns)) == key
                     for generator in symmetry_generators()),
                 "catalog canonicalization is not invariant under a generator")
        keys.add(key)
    _require(tuple(sorted(len(indices) for _, indices in _global_base_classes()))
             == tuple(sorted(move.base_source_class_size
                             for move in catalog.representatives)),
             "catalog class sizes differ from full-group base intersections")
    _require(catalog.orbit_cardinality_sum == UNIQUE_EMBEDDED_MOVE_COUNT,
             "catalog orbit sizes do not cover the deduplicated embedded source")
    return catalog


def bounded_native_shell_search(
    candidate_indices: Iterable[int] = range(512),
    *,
    pair_work_limit: int = 100_000,
    result_limit: int = 256,
) -> dict[str, object]:
    """Search a declared bounded U3 domain for weight-three native null words.

    The result is a bounded experiment, not a native-shell completeness claim.
    Embedded-corner hits are labelled and retained rather than confused with
    newly native U3 structure.
    """

    indices = tuple(candidate_indices)
    _require(indices == tuple(sorted(set(indices)))
             and all(type(index) is int and 0 <= index < 91_125 for index in indices),
             "native-shell candidate domain is not a canonical U3 index set")
    _require(type(pair_work_limit) is int and pair_work_limit >= 0
             and type(result_limit) is int and result_limit > 0,
             "native-shell work limit must be nonnegative and result limit positive")
    records = compile_columns()
    total_pairs = len(indices) * (len(indices) - 1) // 2
    by_mask = {records[index].expansion_mask: index for index in indices}
    _require(len(by_mask) == len(indices), "U3 dictionary expansion is not injective")
    results: set[tuple[int, int, int]] = set()
    work = 0
    exhausted = True
    for left_position, left in enumerate(indices):
        for right in indices[left_position + 1:]:
            if work >= pair_work_limit:
                exhausted = False
                break
            work += 1
            third = by_mask.get(records[left].expansion_mask
                                ^ records[right].expansion_mask)
            if third is not None and third not in (left, right):
                word = tuple(sorted((left, right, third)))
                residual = 0
                for column in word:
                    residual ^= records[column].expansion_mask
                _require(residual == 0, "native-shell search emitted a non-null word")
                results.add(word)
                if len(results) >= result_limit:
                    exhausted = False
                    break
        if not exhausted:
            break
    # A result ceiling reached on the final pair still exhausts the domain.
    exhausted = work == total_pairs
    ordered = tuple(sorted(results))
    embedded = []
    native_to_embedded_test = []
    for word in ordered:
        try:
            canonical_embedded_move(word)
        except U3MoveError:
            native_to_embedded_test.append(word)
        else:
            embedded.append(word)
    return {
        "schema": "U3-NATIVE-SHELL-BOUNDED-V1",
        "candidate_count": len(indices),
        "pair_work_limit": pair_work_limit,
        "pairs_tested": work,
        "total_domain_pairs": total_pairs,
        "domain_pair_scan_exhausted": exhausted,
        "first_unvisited_pair_ordinal": None if exhausted else work,
        "result_limit": result_limit,
        "weight_three_hits": [list(word) for word in ordered],
        "embedded_corner_hits": len(embedded),
        "not_in_embedded_catalog_hits": len(native_to_embedded_test),
        "native_u3_shell_complete": False,
    }


__all__ = [
    "BASE_CORNER", "EMBEDDED_CATALOG_SHA256", "EMBEDDED_SOURCE_COUNT",
    "UNIQUE_EMBEDDED_MOVE_COUNT",
    "EmbeddedNullMove",
    "NullMoveCatalog", "SignedMoveTerm", "U3MoveError", "base_corner_stabilizer",
    "bounded_native_shell_search", "build_null_move_catalog",
    "canonical_embedded_move", "corner_embedding", "corners", "embedded_move",
    "iter_embedded_moves", "verify_embedded_move", "verify_full_embedded_source",
    "verify_null_move_catalog",
]
