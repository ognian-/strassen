"""Exact eight-sector block-26 controls for Plan 14.

Both presentations are constructed sector by sector from ``[3]=[2]+[1]``.
The second applies a deterministic integral upper-unipotent sandwich inside
each non-corner rectangular block.  These are block-separated controls: the
shear is not advertised as a junction generator.
"""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from functools import lru_cache
from itertools import product

from brent import (
    check_brent,
    matrix_multiplication_target,
    naive_decomposition,
    strassen_decomposition,
)
from equivalence import SandwichWitness
from exact_linalg import Z
from tensor_scheme import Decomposition, MatrixFormat, RankOneTerm
from u3_anchor import spatial_class
from u3_branch import stable_digest
from u3_compiler import compile_columns
from u3_symmetry import canonical_word


GLOBAL_FORMAT = MatrixFormat(3, 3, 3)
AXIS_PARTS = ((0, 1), (2,))
UPPER_UNIPOTENT = ((1, 1), (0, 1))
EXPECTED_SHEARED_PROFILES = (
    ("111", 1), ("112", 6), ("121", 4), ("122", 2),
    ("211", 8), ("212", 2), ("221", 2), ("222", 1),
)


class Plan14BlockError(ValueError):
    """An eight-sector fixture fails its exact block or dictionary contract."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise Plan14BlockError(message)


def _identity(size: int) -> tuple[tuple[int, ...], ...]:
    return tuple(tuple(int(row == column) for column in range(size))
                 for row in range(size))


def _support_key(term: RankOneTerm) -> tuple[int, int, int]:
    return tuple(sum(1 << index for index, value in enumerate(factor) if value)
                 for factor in term.factors)  # type: ignore[return-value]


@lru_cache(maxsize=1)
def _column_by_support() -> dict[tuple[int, int, int], int]:
    output = {
        record.factor_support_masks: record.index for record in compile_columns()
    }
    _require(len(output) == 91_125, "U3 support-column keys are not injective")
    return output


def _embed_term(
    local: RankOneTerm,
    local_format: MatrixFormat,
    axes: tuple[tuple[int, ...], tuple[int, ...], tuple[int, ...]],
) -> RankOneTerm:
    """Embed one rectangular term into its coordinate sector of U3."""

    expected = local_format.tensor_space(Z)
    _require(local.space == expected, "local block term has the wrong typed space")
    shapes = (
        (local_format.m, local_format.n),
        (local_format.n, local_format.p),
        (local_format.m, local_format.p),
    )
    coordinate_axes = ((axes[0], axes[1]), (axes[1], axes[2]),
                       (axes[0], axes[2]))
    factors = []
    for factor, vector in enumerate(local.factors):
        rows, columns = shapes[factor]
        row_axis, column_axis = coordinate_axes[factor]
        _require(len(vector) == rows * columns
                 and len(row_axis) == rows and len(column_axis) == columns,
                 "rectangular factor/axis dimensions disagree")
        output = [0] * 9
        for local_index, coefficient in enumerate(vector):
            if not coefficient:
                continue
            row, column = divmod(local_index, columns)
            global_index = GLOBAL_FORMAT.flat_index(
                factor, row_axis[row], column_axis[column]
            )
            output[global_index] = int(coefficient)
        factors.append(tuple(output))
    return RankOneTerm(GLOBAL_FORMAT.tensor_space(Z), tuple(factors))


def _local_sector_decomposition(
    dimensions: tuple[int, int, int], *, sheared: bool,
) -> tuple[Decomposition, int | None]:
    local_format = MatrixFormat(*dimensions)
    if dimensions == (2, 2, 2):
        return strassen_decomposition(Z), None
    source = naive_decomposition(local_format, Z)
    if not sheared or dimensions == (1, 1, 1):
        return source, None
    shear_axis = next(axis for axis, size in enumerate(dimensions) if size == 2)
    matrices = [_identity(size) for size in dimensions]
    matrices[shear_axis] = UPPER_UNIPOTENT
    witness = SandwichWitness(
        local_format, Z, matrices[0], matrices[1], matrices[2]
    )
    transformed = witness.apply(source)
    target = matrix_multiplication_target(local_format, Z)
    _require(check_brent(source, target).valid
             and check_brent(transformed, target).valid,
             "local upper-unipotent block failed exact Brent replay")
    return transformed, shear_axis


@dataclass(frozen=True, slots=True)
class BlockTermProvenance:
    column_index: int
    sector: tuple[int, int, int]
    dimensions: tuple[int, int, int]
    local_term_ordinal: int
    shear_axis: int | None

    def to_data(self) -> dict[str, object]:
        return {
            "column_index": self.column_index,
            "sector": list(self.sector),
            "dimensions": list(self.dimensions),
            "local_term_ordinal": self.local_term_ordinal,
            "shear_axis": self.shear_axis,
        }


@dataclass(frozen=True, slots=True)
class Block26Control:
    name: str
    construction: str
    indices: tuple[int, ...]
    decomposition: Decomposition
    provenance: tuple[BlockTermProvenance, ...]
    goal_buckets: tuple[int, int, int]
    profile_inventory: tuple[tuple[str, int], ...]
    spatial_inventory: tuple[tuple[str, int], ...]
    cell_multiplicities: tuple[tuple[int, int], ...]
    canonical_support_word: tuple[int, ...]
    control_sha256: str

    def __post_init__(self) -> None:
        _require(self.name in {"coordinate-block-26", "sheared-block-26"},
                 "unknown block-26 control name")
        _require(type(self.construction) is str and self.construction,
                 "block-26 construction label is empty")
        _require(self.indices == tuple(sorted(set(self.indices)))
                 and len(self.indices) == 26,
                 "block-26 support word is not 26 sorted distinct columns")
        _require(type(self.decomposition) is Decomposition
                 and self.decomposition.space == GLOBAL_FORMAT.tensor_space(Z)
                 and self.decomposition.slot_count == 26
                 and self.decomposition.is_nonzero_presentation,
                 "block-26 decomposition has the wrong typed term locus")
        _require(len(self.provenance) == 26
                 and tuple(row.column_index for row in self.provenance)
                 == self.indices,
                 "block-26 provenance does not align with its sorted word")
        _require(self.goal_buckets[0] + self.goal_buckets[1]
                 + self.goal_buckets[2] == 26,
                 "block-26 goal buckets do not sum to 26")
        _require(sum(count for _, count in self.profile_inventory) == 26
                 and sum(count for _, count in self.spatial_inventory) == 26,
                 "block-26 inventory does not sum to 26")
        _require(self.canonical_support_word == tuple(sorted(set(
            self.canonical_support_word
        ))) and len(self.canonical_support_word) == 26,
                 "block-26 canonical support word is malformed")
        expected_digest = stable_digest({
            "schema": "plan14_block26_control_v1",
            "name": self.name,
            "construction": self.construction,
            "indices": list(self.indices),
            "factors": [[list(factor) for factor in term.factors]
                        for term in self.decomposition.terms],
            "provenance": [row.to_data() for row in self.provenance],
            "goal_buckets": list(self.goal_buckets),
            "profile_inventory": [list(item) for item in self.profile_inventory],
            "spatial_inventory": [list(item) for item in self.spatial_inventory],
            "cell_multiplicities": [list(item) for item in self.cell_multiplicities],
            "canonical_support_word": list(self.canonical_support_word),
        })
        _require(self.control_sha256 == expected_digest,
                 "block-26 digest does not bind its literal construction")
        _require(verify_block_control(self), "block-26 control failed live replay")

    def to_data(self) -> dict[str, object]:
        return {
            "name": self.name,
            "construction": self.construction,
            "indices": list(self.indices),
            "provenance": [row.to_data() for row in self.provenance],
            "goal_buckets": list(self.goal_buckets),
            "profile_inventory": [list(item) for item in self.profile_inventory],
            "spatial_inventory": [list(item) for item in self.spatial_inventory],
            "cell_multiplicities": [list(item) for item in self.cell_multiplicities],
            "canonical_support_word": list(self.canonical_support_word),
            "equations_checked": 729,
            "coefficient_ring": "Z",
            "control_sha256": self.control_sha256,
        }


def _derived_inventories(
    indices: tuple[int, ...], decomposition: Decomposition,
) -> tuple[
    tuple[int, int, int], tuple[tuple[str, int], ...],
    tuple[tuple[str, int], ...], tuple[tuple[int, int], ...],
]:
    records = compile_columns()
    buckets = Counter(records[index].goal_bucket for index in indices)
    profiles = Counter(records[index].profile for index in indices)
    spatial = Counter(spatial_class(records[index]) for index in indices)
    multiplicities = Counter()
    for term in decomposition.terms:
        for coordinate, _ in term.expand().entries:
            multiplicities[coordinate] += 1
    by_multiplicity = Counter(multiplicities.values())
    return (
        tuple(buckets[bucket] for bucket in range(3)),  # type: ignore[return-value]
        tuple(sorted(profiles.items())),
        tuple(sorted(spatial.items())),
        tuple(sorted(by_multiplicity.items())),
    )


def verify_block_control(control: Block26Control) -> bool:
    """Replay all 729 equations and all factor/support bindings."""

    _require(type(control) is Block26Control,
             "block replay requires a Block26Control")
    target = matrix_multiplication_target(GLOBAL_FORMAT, Z)
    check = check_brent(control.decomposition, target)
    _require(check.valid and not check.failing_coordinates,
             "block-26 decomposition fails exact integer Brent equations")
    records = compile_columns()
    _require(len(control.indices) == len(control.decomposition.terms) == 26,
             "block-26 word and factor list have different lengths")
    for index, term in zip(control.indices, control.decomposition.terms):
        _require(term.is_nonzero and _support_key(term)
                 == records[index].factor_support_masks,
                 "block-26 factor support disagrees with its dictionary column")
    derived = _derived_inventories(control.indices, control.decomposition)
    _require(derived == (
        control.goal_buckets, control.profile_inventory,
        control.spatial_inventory, control.cell_multiplicities,
    ), "block-26 stored inventories do not replay")
    _require(canonical_word(control.indices) == control.canonical_support_word,
             "block-26 canonical target-group image changed")
    return True


def _construct_block(*, sheared: bool) -> Block26Control:
    terms_by_column: dict[int, RankOneTerm] = {}
    provenance_by_column: dict[int, BlockTermProvenance] = {}
    for sector in product(range(2), repeat=3):
        axes = tuple(AXIS_PARTS[part] for part in sector)
        dimensions = tuple(len(axis) for axis in axes)
        local, shear_axis = _local_sector_decomposition(
            dimensions, sheared=sheared,
        )
        for local_ordinal, local_term in enumerate(local.terms):
            term = _embed_term(local_term, MatrixFormat(*dimensions), axes)  # type: ignore[arg-type]
            key = _support_key(term)
            try:
                column = _column_by_support()[key]
            except KeyError as exc:
                raise Plan14BlockError(
                    "eight-sector term left the cap-two U3 dictionary"
                ) from exc
            _require(column not in terms_by_column,
                     "eight-sector construction repeated a support column")
            terms_by_column[column] = term
            provenance_by_column[column] = BlockTermProvenance(
                column, sector, dimensions, local_ordinal, shear_axis,
            )
    indices = tuple(sorted(terms_by_column))
    _require(len(indices) == 26, "eight-sector construction did not make 26 terms")
    decomposition = Decomposition(
        GLOBAL_FORMAT.tensor_space(Z),
        tuple(terms_by_column[index] for index in indices),
    )
    provenance = tuple(provenance_by_column[index] for index in indices)
    goal_buckets, profiles, spatial, multiplicities = _derived_inventories(
        indices, decomposition
    )
    canonical = canonical_word(indices)
    name = "sheared-block-26" if sheared else "coordinate-block-26"
    construction = (
        "eight_sectors;Strassen_222;naive_else;first_nontrivial_PQR_"
        "upper_unipotent_internal_shear"
        if sheared else
        "eight_sectors;Strassen_222;naive_else;coordinate_embeddings"
    )
    digest = stable_digest({
        "schema": "plan14_block26_control_v1",
        "name": name,
        "construction": construction,
        "indices": list(indices),
        "factors": [[list(factor) for factor in term.factors]
                    for term in decomposition.terms],
        "provenance": [row.to_data() for row in provenance],
        "goal_buckets": list(goal_buckets),
        "profile_inventory": [list(item) for item in profiles],
        "spatial_inventory": [list(item) for item in spatial],
        "cell_multiplicities": [list(item) for item in multiplicities],
        "canonical_support_word": list(canonical),
    })
    return Block26Control(
        name, construction, indices, decomposition, provenance,
        goal_buckets, profiles, spatial, multiplicities, canonical, digest,
    )


@lru_cache(maxsize=1)
def coordinate_block26_control() -> Block26Control:
    control = _construct_block(sheared=False)
    from plan6_fixtures import block26_u3_fixture

    inherited = block26_u3_fixture()
    _require(control.indices == inherited.indices
             and control.decomposition == inherited.decomposition,
             "eight-sector coordinate root differs from the inherited fixture")
    _require(control.goal_buckets == (0, 25, 1)
             and control.spatial_inventory == (("margin", 19), ("pure", 7))
             and control.cell_multiplicities == ((1, 27), (2, 12)),
             "coordinate block-26 calibration changed")
    return control


@lru_cache(maxsize=1)
def sheared_block26_control() -> Block26Control:
    control = _construct_block(sheared=True)
    _require(control.goal_buckets == (0, 25, 1),
             "sheared block goal-bucket inventory changed")
    _require(control.profile_inventory == EXPECTED_SHEARED_PROFILES,
             "sheared block profile inventory changed")
    _require(control.cell_multiplicities == ((1, 27), (2, 21)),
             "sheared block cell-multiplicity inventory changed")
    _require(control.spatial_inventory == (("margin", 19), ("pure", 7)),
             "internal shear unexpectedly created a junction term")
    return control


@lru_cache(maxsize=1)
def block_controls_report() -> dict[str, object]:
    coordinate = coordinate_block26_control()
    sheared = sheared_block26_control()
    same_orbit = (
        coordinate.canonical_support_word == sheared.canonical_support_word
    )
    _require(not same_orbit,
             "coordinate and sheared support words unexpectedly share an orbit")
    return {
        "kind": "plan14_block26_controls",
        "coordinate": coordinate.to_data(),
        "sheared": sheared.to_data(),
        "declared_group": "(S3^3)_semidirect_S3_order_1296",
        "same_declared_support_orbit": same_orbit,
        "orbit_separation_witness": (
            "profile_inventory" if coordinate.profile_inventory
            != sheared.profile_inventory else "canonical_support_word"
        ),
        "scientific_interpretation": (
            "both roots are block-separated; the internal shear creates no junction"
        ),
    }


__all__ = [
    "Block26Control", "BlockTermProvenance", "EXPECTED_SHEARED_PROFILES",
    "Plan14BlockError", "block_controls_report", "coordinate_block26_control",
    "sheared_block26_control", "verify_block_control",
]
