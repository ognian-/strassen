"""Compact exact records shared by the bounded Plan-14 grammar layers.

The records deliberately distinguish a dictionary support column from an
exact signed rank-one tensor.  A support digest is therefore never accepted
as an endpoint witness: :attr:`ExactSignedEndpoint.signed_entries` is the
literal sparse integral tensor used by the atom join.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Mapping, Sequence

from exact_linalg import Z
from tensor_scheme import MatrixFormat, RankOneTerm, Tensor
from u3_branch import stable_digest


PLAN14_SCHEMA_VERSION = 1
U3_COLUMN_COUNT = 91_125
U3_CELL_COUNT = 729
SparseEntries = tuple[tuple[int, int], ...]
FactorVectors = tuple[tuple[int, ...], tuple[int, ...], tuple[int, ...]]


class Plan14RecordError(ValueError):
    """A Plan-14 exact endpoint or open-molecule record is malformed."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise Plan14RecordError(message)


def _strict_object(
    value: object, *, fields: Sequence[str], label: str
) -> Mapping[str, object]:
    _require(type(value) is dict and set(value) == set(fields),
             f"{label} has missing or extra fields")
    return value  # type: ignore[return-value]


def _is_digest(value: object) -> bool:
    return (type(value) is str and len(value) == 64
            and all(character in "0123456789abcdef" for character in value))


def _sparse_entries(value: object, label: str) -> SparseEntries:
    _require(type(value) in (list, tuple), f"{label} must be an array")
    output = []
    for ordinal, item in enumerate(value):
        _require(type(item) in (list, tuple) and len(item) == 2,
                 f"{label}[{ordinal}] must be a cell/coefficient pair")
        cell, coefficient = item
        _require(type(cell) is int and 0 <= cell < U3_CELL_COUNT,
                 f"{label}[{ordinal}] has an invalid cell")
        _require(type(coefficient) is int and coefficient != 0,
                 f"{label}[{ordinal}] has a zero or nonintegral coefficient")
        output.append((cell, coefficient))
    result = tuple(output)
    _require(result == tuple(sorted(result))
             and len({cell for cell, _ in result}) == len(result),
             f"{label} is not canonically sorted with distinct cells")
    return result


def _factor_vectors(value: object, label: str) -> FactorVectors:
    _require(type(value) in (list, tuple) and len(value) == 3,
             f"{label} must contain three factors")
    factors = []
    for axis, factor in enumerate(value):
        _require(type(factor) in (list, tuple) and len(factor) == 9,
                 f"{label}[{axis}] must have length nine")
        vector = tuple(factor)
        _require(all(type(coefficient) is int for coefficient in vector),
                 f"{label}[{axis}] is not integral")
        _require(any(vector), f"{label}[{axis}] is zero")
        leading = next(coefficient for coefficient in vector if coefficient)
        _require(leading > 0,
                 f"{label}[{axis}] is outside the positive-leading gauge")
        factors.append(vector)
    return tuple(factors)  # type: ignore[return-value]


def flatten_tensor_entries(tensor: Tensor) -> SparseEntries:
    """Encode a typed U3 tensor by row-major cells in ``[0,729)``."""

    expected = MatrixFormat(3, 3, 3).tensor_space(Z)
    _require(type(tensor) is Tensor and tensor.space == expected,
             "sparse encoding requires the integral U3 tensor space")
    return tuple(
        (((first * 9 + second) * 9 + third), int(value))
        for (first, second, third), value in tensor.entries
    )


def tensor_from_sparse(entries: SparseEntries) -> Tensor:
    """Decode the canonical row-major sparse U3 representation."""

    values = _sparse_entries(entries, "sparse tensor")
    space = MatrixFormat(3, 3, 3).tensor_space(Z)
    return Tensor(space, {
        (cell // 81, (cell // 9) % 9, cell % 9): coefficient
        for cell, coefficient in values
    })


def negate_sparse(entries: SparseEntries) -> SparseEntries:
    return tuple((cell, -coefficient) for cell, coefficient in entries)


def add_sparse(*values: SparseEntries) -> SparseEntries:
    coefficients: dict[int, int] = {}
    for entries in values:
        for cell, coefficient in entries:
            coefficients[cell] = coefficients.get(cell, 0) + coefficient
            if coefficients[cell] == 0:
                del coefficients[cell]
    return tuple(sorted(coefficients.items()))


def sparse_digest(entries: SparseEntries) -> str:
    return stable_digest({
        "schema": "plan14_sparse_integral_u3_tensor_v1",
        "entries": [list(item) for item in entries],
    })


ENDPOINT_FIELDS = (
    "role", "presentation_sign", "column_index", "factors",
    "unsigned_entries", "exact_sha256", "support_sha256",
)


@dataclass(frozen=True, slots=True)
class ExactSignedEndpoint:
    """One literal signed rank-one summand of an open presentation."""

    role: str
    presentation_sign: int
    column_index: int
    factors: FactorVectors
    unsigned_entries: SparseEntries
    exact_sha256: str
    support_sha256: str

    def __post_init__(self) -> None:
        _require(type(self.role) is str and self.role in {
            "seed_target", "goal_source_0", "goal_source_1",
        }, "unknown open-endpoint role")
        _require(type(self.presentation_sign) is int
                 and self.presentation_sign in (-1, 1),
                 "endpoint presentation sign must be plus or minus one")
        _require(type(self.column_index) is int
                 and 0 <= self.column_index < U3_COLUMN_COUNT,
                 "endpoint column is outside the U3 dictionary")
        factors = _factor_vectors(self.factors, "endpoint factors")
        entries = _sparse_entries(self.unsigned_entries, "endpoint entries")
        _require(entries, "endpoint tensor is zero")
        space = MatrixFormat(3, 3, 3).tensor_space(Z)
        _require(flatten_tensor_entries(RankOneTerm(space, factors).expand()) == entries,
                 "endpoint factors do not expand to its literal tensor")
        _require(_is_digest(self.exact_sha256)
                 and self.exact_sha256 == sparse_digest(self.signed_entries),
                 "endpoint exact digest does not bind its signed tensor")
        expected_support = stable_digest({
            "schema": "plan14_support_column_v1",
            "column_index": self.column_index,
            "supports": [
                [index for index, coefficient in enumerate(factor) if coefficient]
                for factor in factors
            ],
        })
        _require(_is_digest(self.support_sha256)
                 and self.support_sha256 == expected_support,
                 "endpoint support digest does not bind its factor supports")

    @classmethod
    def from_term(
        cls, role: str, presentation_sign: int, column_index: int,
        term: RankOneTerm,
    ) -> "ExactSignedEndpoint":
        _require(type(term) is RankOneTerm
                 and term.space == MatrixFormat(3, 3, 3).tensor_space(Z),
                 "endpoint source must be an integral U3 rank-one term")
        normalized = []
        side = presentation_sign
        for factor in term.factors:
            vector = tuple(int(value) for value in factor)
            leading = next(value for value in vector if value)
            if leading < 0:
                vector = tuple(-value for value in vector)
                side *= -1
            normalized.append(vector)
        factors: FactorVectors = tuple(normalized)  # type: ignore[assignment]
        normalized_term = RankOneTerm(term.space, factors)
        unsigned = flatten_tensor_entries(normalized_term.expand())
        signed = unsigned if side == 1 else negate_sparse(unsigned)
        support_sha256 = stable_digest({
            "schema": "plan14_support_column_v1",
            "column_index": column_index,
            "supports": [
                [index for index, coefficient in enumerate(factor) if coefficient]
                for factor in factors
            ],
        })
        return cls(
            role, side, column_index, factors, unsigned,
            sparse_digest(signed), support_sha256,
        )

    @property
    def signed_entries(self) -> SparseEntries:
        return (self.unsigned_entries if self.presentation_sign == 1
                else negate_sparse(self.unsigned_entries))

    @property
    def signed_signature(self) -> SparseEntries:
        """Literal join key; unlike a hash, this is the endpoint witness."""

        return self.signed_entries

    def to_rank_one_term(self) -> RankOneTerm:
        space = MatrixFormat(3, 3, 3).tensor_space(Z)
        return RankOneTerm(space, self.factors)

    def to_data(self) -> dict[str, object]:
        return {
            "role": self.role,
            "presentation_sign": self.presentation_sign,
            "column_index": self.column_index,
            "factors": [list(factor) for factor in self.factors],
            "unsigned_entries": [list(item) for item in self.unsigned_entries],
            "exact_sha256": self.exact_sha256,
            "support_sha256": self.support_sha256,
        }

    @classmethod
    def from_data(cls, value: object) -> "ExactSignedEndpoint":
        row = _strict_object(value, fields=ENDPOINT_FIELDS, label="endpoint")
        return cls(
            row["role"], row["presentation_sign"], row["column_index"],
            _factor_vectors(row["factors"], "endpoint factors"),
            _sparse_entries(row["unsigned_entries"], "endpoint entries"),
            row["exact_sha256"], row["support_sha256"],
        )  # type: ignore[arg-type]


MOLECULE_FIELDS = (
    "schema_version", "molecule_id", "edge_ordinal", "edge_distance",
    "goal_pair", "seed_index", "endpoints", "boundary_entries",
    "boundary_inside", "boundary_outside", "source_cost", "target_cost",
    "profile", "spatial_class", "curvature", "boundary_sha256",
)


@dataclass(frozen=True, slots=True)
class OpenSeedMolecule:
    """Canonical open arrow ``E_u + E_v -> T_s`` and its boundary."""

    molecule_id: str
    edge_ordinal: int
    edge_distance: int
    goal_pair: tuple[int, int]
    seed_index: int
    endpoints: tuple[
        ExactSignedEndpoint, ExactSignedEndpoint, ExactSignedEndpoint
    ]
    boundary_entries: SparseEntries
    boundary_inside: SparseEntries
    boundary_outside: SparseEntries
    source_cost: int
    target_cost: int
    profile: str
    spatial_class: str
    curvature: int
    boundary_sha256: str
    schema_version: int = PLAN14_SCHEMA_VERSION

    def __post_init__(self) -> None:
        _require(self.schema_version == PLAN14_SCHEMA_VERSION,
                 "open-molecule schema version changed")
        _require(type(self.molecule_id) is str and self.molecule_id.startswith("L0-"),
                 "open-molecule ID is malformed")
        _require(type(self.edge_ordinal) is int and 0 <= self.edge_ordinal < 171,
                 "open-molecule edge ordinal is malformed")
        _require(type(self.edge_distance) is int and self.edge_distance in (1, 2, 3),
                 "open-molecule edge distance is malformed")
        _require(type(self.goal_pair) is tuple and len(self.goal_pair) == 2
                 and self.goal_pair == tuple(sorted(set(self.goal_pair)))
                 and all(type(goal) is int and 0 <= goal < U3_CELL_COUNT
                         for goal in self.goal_pair),
                 "open-molecule goal pair is malformed")
        _require(type(self.seed_index) is int and 0 <= self.seed_index < U3_COLUMN_COUNT,
                 "open-molecule seed column is malformed")
        _require(type(self.endpoints) is tuple and len(self.endpoints) == 3
                 and all(type(endpoint) is ExactSignedEndpoint
                         for endpoint in self.endpoints)
                 and tuple(endpoint.role for endpoint in self.endpoints) == (
                     "seed_target", "goal_source_0", "goal_source_1",
                 ), "open-molecule endpoints are malformed or reordered")
        _require(self.endpoints[0].column_index == self.seed_index,
                 "open-molecule target endpoint is not its seed")
        boundary = _sparse_entries(self.boundary_entries, "open boundary")
        inside = _sparse_entries(self.boundary_inside, "inside boundary")
        outside = _sparse_entries(self.boundary_outside, "outside boundary")
        _require(boundary and add_sparse(inside, outside) == boundary
                 and not ({cell for cell, _ in inside}
                          & {cell for cell, _ in outside}),
                 "inside/outside boundary partition is malformed")
        _require(add_sparse(*(endpoint.signed_entries
                              for endpoint in self.endpoints)) == boundary,
                 "endpoint sum does not equal the stored open boundary")
        _require((self.source_cost, self.target_cost) == (2, 1),
                 "canonical open-molecule cost changed")
        _require(self.profile in {
            "111", "112", "121", "122", "211", "212", "221", "222",
        }, "open-molecule profile is unknown")
        _require(self.spatial_class in {"pure", "junction", "margin"},
                 "open-molecule spatial class is unknown")
        _require(type(self.curvature) is int and self.curvature in (0, 1, 4),
                 "open-molecule curvature is malformed")
        _require(_is_digest(self.boundary_sha256)
                 and self.boundary_sha256 == sparse_digest(boundary),
                 "open-boundary digest does not bind its literal entries")

    @property
    def support_columns(self) -> tuple[int, int, int]:
        return tuple(endpoint.column_index for endpoint in self.endpoints)  # type: ignore[return-value]

    @property
    def deficit(self) -> int:
        return self.source_cost - self.target_cost

    def endpoint_by_role(self, role: str) -> ExactSignedEndpoint:
        try:
            return next(endpoint for endpoint in self.endpoints if endpoint.role == role)
        except StopIteration as exc:
            raise Plan14RecordError(f"molecule has no endpoint role {role!r}") from exc

    def to_data(self) -> dict[str, object]:
        return {
            "schema_version": self.schema_version,
            "molecule_id": self.molecule_id,
            "edge_ordinal": self.edge_ordinal,
            "edge_distance": self.edge_distance,
            "goal_pair": list(self.goal_pair),
            "seed_index": self.seed_index,
            "endpoints": [endpoint.to_data() for endpoint in self.endpoints],
            "boundary_entries": [list(item) for item in self.boundary_entries],
            "boundary_inside": [list(item) for item in self.boundary_inside],
            "boundary_outside": [list(item) for item in self.boundary_outside],
            "source_cost": self.source_cost,
            "target_cost": self.target_cost,
            "profile": self.profile,
            "spatial_class": self.spatial_class,
            "curvature": self.curvature,
            "boundary_sha256": self.boundary_sha256,
        }

    @classmethod
    def from_data(cls, value: object) -> "OpenSeedMolecule":
        row = _strict_object(value, fields=MOLECULE_FIELDS, label="open molecule")
        endpoints_value = row["endpoints"]
        _require(type(endpoints_value) in (list, tuple) and len(endpoints_value) == 3,
                 "open molecule needs three endpoint rows")
        return cls(
            row["molecule_id"], row["edge_ordinal"], row["edge_distance"],
            tuple(row["goal_pair"]), row["seed_index"],  # type: ignore[arg-type]
            tuple(ExactSignedEndpoint.from_data(item)
                  for item in endpoints_value),  # type: ignore[arg-type]
            _sparse_entries(row["boundary_entries"], "open boundary"),
            _sparse_entries(row["boundary_inside"], "inside boundary"),
            _sparse_entries(row["boundary_outside"], "outside boundary"),
            row["source_cost"], row["target_cost"], row["profile"],
            row["spatial_class"], row["curvature"], row["boundary_sha256"],
            row["schema_version"],
        )  # type: ignore[arg-type]


@dataclass(frozen=True, slots=True)
class EndpointReference:
    """Compact provenance row stored in the exact endpoint inverted index."""

    molecule_id: str
    molecule_ordinal: int
    endpoint_role: str
    column_index: int


__all__ = [
    "ENDPOINT_FIELDS", "MOLECULE_FIELDS", "PLAN14_SCHEMA_VERSION",
    "EndpointReference", "ExactSignedEndpoint", "FactorVectors",
    "OpenSeedMolecule", "Plan14RecordError", "SparseEntries", "add_sparse",
    "flatten_tensor_entries", "negate_sparse", "sparse_digest",
    "tensor_from_sparse",
]
