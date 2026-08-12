"""Exact canonical open-seed molecule library for Plan 14.

Every row is the literal integral arrow ``E_u + E_v -> T_s``.  Its boundary
``T_s - E_u - E_v`` is retained as a sparse 729-coordinate tensor; no GF(2)
or support-only surrogate is used by the endpoint join.
"""

from __future__ import annotations

from collections import Counter, defaultdict
from functools import lru_cache
from types import MappingProxyType
from typing import Mapping

from exact_linalg import Z
from plan14_records import (
    EndpointReference,
    ExactSignedEndpoint,
    OpenSeedMolecule,
    SparseEntries,
    add_sparse,
    negate_sparse,
    sparse_digest,
)
from tensor_scheme import RankOneTerm
from u3_anchor import base_corner_cells, residual_edges, spatial_class
from u3_branch import stable_digest
from u3_compiler import compile_columns
from u3_search import decomposition_from_indices
from u3_symmetry import goal_cells


EXPECTED_OPEN_MOLECULE_COUNT = 531
EXPECTED_DISTANCE_COUNTS = {1: 405, 2: 78, 3: 48}


class Plan14MoleculeError(ValueError):
    """The canonical L0 catalog or a supplied primitive fails literal replay."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise Plan14MoleculeError(message)


@lru_cache(maxsize=None)
def _canonical_term(index: int) -> RankOneTerm:
    records = compile_columns()
    _require(type(index) is int and 0 <= index < len(records),
             "canonical term index is outside the dictionary")
    return decomposition_from_indices((index,), ring=Z).terms[0]


@lru_cache(maxsize=1)
def singleton_index_by_goal() -> Mapping[int, int]:
    """Return the unique positive singleton dictionary term for every goal."""

    output = {
        record.goal_pins[0]: record.index
        for record in compile_columns()
        if (record.profile == "111" and record.goal_bucket == 1
            and not record.junk_cells)
    }
    _require(len(output) == len(goal_cells()) == 27
             and set(output) == set(goal_cells()),
             "goal-singleton section changed")
    return MappingProxyType(dict(sorted(output.items())))


def _molecule_id(edge_ordinal: int, seed_ordinal: int, seed_index: int) -> str:
    return f"L0-e{edge_ordinal:03d}-s{seed_ordinal:02d}-c{seed_index:05d}"


def _build_molecule(
    edge_ordinal: int, seed_ordinal: int, seed_index: int,
) -> OpenSeedMolecule:
    edges = residual_edges()
    _require(0 <= edge_ordinal < len(edges), "open edge ordinal is out of range")
    edge = edges[edge_ordinal]
    _require(0 <= seed_ordinal < len(edge.seed_indices)
             and edge.seed_indices[seed_ordinal] == seed_index,
             "open seed ordinal/index binding changed")
    records = compile_columns()
    seed_record = records[seed_index]
    _require(seed_record.goal_pins == edge.endpoints
             and seed_record.goal_bucket == 2,
             "open seed no longer covers its residual goal pair")

    singleton_map = singleton_index_by_goal()
    singleton_indices = tuple(singleton_map[goal] for goal in edge.endpoints)
    endpoints = (
        ExactSignedEndpoint.from_term(
            "seed_target", 1, seed_index, _canonical_term(seed_index),
        ),
        ExactSignedEndpoint.from_term(
            "goal_source_0", -1, singleton_indices[0],
            _canonical_term(singleton_indices[0]),
        ),
        ExactSignedEndpoint.from_term(
            "goal_source_1", -1, singleton_indices[1],
            _canonical_term(singleton_indices[1]),
        ),
    )
    boundary = add_sparse(*(endpoint.signed_entries for endpoint in endpoints))
    _require(boundary, "canonical seed unexpectedly has zero open boundary")
    inside_cells = set(base_corner_cells())
    inside = tuple(item for item in boundary if item[0] in inside_cells)
    outside = tuple(item for item in boundary if item[0] not in inside_cells)
    return OpenSeedMolecule(
        molecule_id=_molecule_id(edge_ordinal, seed_ordinal, seed_index),
        edge_ordinal=edge_ordinal,
        edge_distance=edge.distance,
        goal_pair=edge.endpoints,
        seed_index=seed_index,
        endpoints=endpoints,
        boundary_entries=boundary,
        boundary_inside=inside,
        boundary_outside=outside,
        source_cost=2,
        target_cost=1,
        profile=seed_record.profile,
        spatial_class=spatial_class(seed_record),
        curvature=seed_record.local_rectangle_codimension,
        boundary_sha256=sparse_digest(boundary),
    )


@lru_cache(maxsize=1)
def open_seed_molecules() -> tuple[OpenSeedMolecule, ...]:
    """Materialize all 531 canonical L0 primitives in residual-edge order."""

    output = []
    for edge in residual_edges():
        for seed_ordinal, seed_index in enumerate(edge.seed_indices):
            output.append(_build_molecule(edge.ordinal, seed_ordinal, seed_index))
    result = tuple(output)
    _require(len(result) == EXPECTED_OPEN_MOLECULE_COUNT
             and len({row.molecule_id for row in result}) == len(result),
             "canonical open-molecule population changed")
    _require(Counter(row.edge_distance for row in result)
             == Counter(EXPECTED_DISTANCE_COUNTS),
             "canonical open-molecule distance population changed")
    _require(all(verify_open_seed_molecule(row) for row in result),
             "canonical open-molecule replay failed")
    return result


def verify_open_seed_molecule(molecule: OpenSeedMolecule) -> bool:
    """Rebuild one primitive from live dictionary data and compare literally."""

    _require(type(molecule) is OpenSeedMolecule,
             "open-molecule replay needs the canonical record type")
    edges = residual_edges()
    _require(0 <= molecule.edge_ordinal < len(edges),
             "open-molecule edge ordinal is outside the live graph")
    edge = edges[molecule.edge_ordinal]
    _require(molecule.goal_pair == edge.endpoints
             and molecule.edge_distance == edge.distance
             and molecule.seed_index in edge.seed_indices,
             "open-molecule edge/seed data disagrees with the live graph")
    seed_ordinal = edge.seed_indices.index(molecule.seed_index)
    _require(molecule.molecule_id
             == _molecule_id(edge.ordinal, seed_ordinal, molecule.seed_index),
             "open-molecule ID does not bind its live provenance")

    records = compile_columns()
    seed_record = records[molecule.seed_index]
    _require(seed_record.goal_pins == molecule.goal_pair
             and seed_record.profile == molecule.profile
             and spatial_class(seed_record) == molecule.spatial_class
             and seed_record.local_rectangle_codimension == molecule.curvature,
             "open-molecule support annotations disagree with its live seed")
    singleton_map = singleton_index_by_goal()
    expected_columns = (
        molecule.seed_index,
        singleton_map[molecule.goal_pair[0]],
        singleton_map[molecule.goal_pair[1]],
    )
    _require(molecule.support_columns == expected_columns,
             "open-molecule endpoint columns disagree with its goal section")
    expected_roles = ("seed_target", "goal_source_0", "goal_source_1")
    expected_signs = (1, -1, -1)
    for endpoint, role, sign, index in zip(
        molecule.endpoints, expected_roles, expected_signs, expected_columns
    ):
        expected = ExactSignedEndpoint.from_term(
            role, sign, index, _canonical_term(index),
        )
        _require(endpoint == expected,
                 "open-molecule endpoint differs from its exact factor section")

    boundary = add_sparse(*(endpoint.signed_entries
                            for endpoint in molecule.endpoints))
    _require(boundary == molecule.boundary_entries and boundary,
             "open-molecule boundary does not replay")
    _require(sparse_digest(boundary) == molecule.boundary_sha256,
             "open-molecule boundary digest changed")
    inside_cells = set(base_corner_cells())
    _require(molecule.boundary_inside
             == tuple(item for item in boundary if item[0] in inside_cells)
             and molecule.boundary_outside
             == tuple(item for item in boundary if item[0] not in inside_cells),
             "open-molecule corner boundary split changed")
    _require((molecule.source_cost, molecule.target_cost, molecule.deficit)
             == (2, 1, 1), "open-molecule cost orientation changed")
    return True


@lru_cache(maxsize=1)
def exact_endpoint_index(
) -> Mapping[SparseEntries, tuple[EndpointReference, ...]]:
    """Index literal signed primitive endpoints for the streamed atom join."""

    by_signature: dict[SparseEntries, list[EndpointReference]] = defaultdict(list)
    for molecule_ordinal, molecule in enumerate(open_seed_molecules()):
        for endpoint in molecule.endpoints:
            by_signature[endpoint.signed_signature].append(EndpointReference(
                molecule.molecule_id, molecule_ordinal, endpoint.role,
                endpoint.column_index,
            ))
    return MappingProxyType({
        signature: tuple(references)
        for signature, references in sorted(
            by_signature.items(), key=lambda item: item[0]
        )
    })


@lru_cache(maxsize=1)
def support_endpoint_index(
) -> Mapping[int, tuple[EndpointReference, ...]]:
    """Coarse diagnostic index; it is never an applicability oracle."""

    by_column: dict[int, list[EndpointReference]] = defaultdict(list)
    for molecule_ordinal, molecule in enumerate(open_seed_molecules()):
        for endpoint in molecule.endpoints:
            by_column[endpoint.column_index].append(EndpointReference(
                molecule.molecule_id, molecule_ordinal, endpoint.role,
                endpoint.column_index,
            ))
    return MappingProxyType({
        column: tuple(references) for column, references in sorted(by_column.items())
    })


@lru_cache(maxsize=1)
def open_molecule_report() -> dict[str, object]:
    rows = open_seed_molecules()
    profile = Counter(row.profile for row in rows)
    spatial = Counter(row.spatial_class for row in rows)
    boundary_size = Counter(len(row.boundary_entries) for row in rows)
    inside_size = Counter(len(row.boundary_inside) for row in rows)
    endpoint_index = exact_endpoint_index()
    payload = [row.to_data() for row in rows]
    return {
        "kind": "plan14_open_seed_molecule_catalog",
        "schema_version": 1,
        "molecule_count": len(rows),
        "distance_counts": dict(sorted(Counter(
            row.edge_distance for row in rows
        ).items())),
        "profile_counts": dict(sorted(profile.items())),
        "spatial_counts": dict(sorted(spatial.items())),
        "boundary_size_counts": dict(sorted(boundary_size.items())),
        "inside_boundary_size_counts": dict(sorted(inside_size.items())),
        "nonzero_boundary_count": sum(bool(row.boundary_entries) for row in rows),
        "cost_counts": {"2_to_1": len(rows)},
        "endpoint_reference_count": sum(len(value) for value in endpoint_index.values()),
        "distinct_exact_signed_endpoint_count": len(endpoint_index),
        "catalog_sha256": stable_digest({
            "schema": "plan14_open_seed_molecule_catalog_v1",
            "rows": payload,
        }),
    }


__all__ = [
    "EXPECTED_DISTANCE_COUNTS", "EXPECTED_OPEN_MOLECULE_COUNT",
    "Plan14MoleculeError", "exact_endpoint_index", "open_molecule_report",
    "open_seed_molecules", "singleton_index_by_goal", "support_endpoint_index",
    "verify_open_seed_molecule",
]
