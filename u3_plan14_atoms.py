#!/usr/bin/env python3
"""Complete exact one-step atom shell for Plan 14.

The join in this module is deliberately stricter than the older support-only
move layer.  A support column says where a rank-one tensor can be nonzero; an
``ExactPresentationTerm`` records its literal integral factors and the side of
the open presentation on which it occurs.  Only equality of the expanded
signed tensor, up to reversal of the whole zero relation, licenses a rewrite.

The declared shell is finite: the base corner, its six 221 neighbours, and
the first 3,000 certified U2 atoms in each corner.  The source table is kept
even when several sources produce the same global relation or presentation.
"""

from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import dataclass, replace
from functools import lru_cache
from typing import Iterable, Mapping, Sequence

from exact_linalg import Z
from plan14_records import (
    FactorVectors,
    OpenSeedMolecule,
    SparseEntries,
    add_sparse,
    flatten_tensor_entries,
    negate_sparse,
    sparse_digest,
)
from plan6_fixtures import block26_u3_fixture
from tensor_scheme import MatrixFormat, RankOneTerm
from u3_anchor import BASE_CORNER, spatial_class
from u3_branch import stable_digest
from u3_compiler import compile_columns, support_mask
from u3_moves import (
    U2_WEIGHT3_COUNT,
    EmbeddedNullMove,
    SignedMoveTerm,
    corners,
    embedded_move,
)
from u3_plan14_molecules import (
    exact_endpoint_index,
    open_seed_molecules,
    support_endpoint_index,
)


PLAN14_DECLARED_CORNER_COUNT = 7
PLAN14_ATOMS_PER_CORNER = U2_WEIGHT3_COUNT
PLAN14_SOURCE_ATOM_COUNT = PLAN14_DECLARED_CORNER_COUNT * PLAN14_ATOMS_PER_CORNER
PLAN14_ATOM_ENDPOINT_COUNT = 3 * PLAN14_SOURCE_ATOM_COUNT
MAX_RETAINED_CANONICAL_NODES = 250_000
MAX_EXACT_ENDPOINT_REPLAYS = 100_000


class Plan14AtomError(ValueError):
    """The declared atom shell or an exact substitution is malformed."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise Plan14AtomError(message)


def _negate_factor(factor: Sequence[int]) -> tuple[int, ...]:
    return tuple(-value for value in factor)


def _canonical_factor_gauge(
    factors: FactorVectors,
) -> tuple[int, FactorVectors]:
    """Make all three leading entries positive and return the extracted sign.

    Multiplying the three factors by their old leading signs changes their
    tensor product by the product of those signs.  The caller places that one
    product in the external presentation coefficient.  Consequently the
    represented signed summand is unchanged, while its sign is stored once
    and is independent of factor-gauge choices.
    """

    _require(len(factors) == 3 and all(len(factor) == 9 for factor in factors),
             "rank-one factors must be three vectors of length nine")
    _require(all(any(factor) for factor in factors), "rank-one factor is zero")
    first_signs = []
    for factor in factors:
        leading = next(value for value in factor if value)
        _require(leading in (-1, 1), "factor has a non-unit leading entry")
        first_signs.append(leading)
    result = tuple(
        tuple(sign * value for value in factor)
        for sign, factor in zip(first_signs, factors)
    )
    extracted = first_signs[0] * first_signs[1] * first_signs[2]
    return extracted, result  # type: ignore[return-value]


def _factor_support_masks(factors: FactorVectors) -> tuple[int, int, int]:
    return tuple(
        sum(1 << index for index, value in enumerate(factor) if value)
        for factor in factors
    )  # type: ignore[return-value]


@dataclass(frozen=True, slots=True)
class ExactPresentationTerm:
    """One literal rank-one term and its source/target side in an open arrow."""

    presentation_sign: int
    column_index: int
    factors: FactorVectors
    unsigned_entries: SparseEntries

    def __post_init__(self) -> None:
        _require(self.presentation_sign in (-1, 1),
                 "presentation term sign must be plus or minus one")
        records = compile_columns()
        _require(type(self.column_index) is int
                 and 0 <= self.column_index < len(records),
                 "presentation term column is outside the U3 dictionary")
        extracted, canonical = _canonical_factor_gauge(self.factors)
        _require(extracted == 1 and self.factors == canonical,
                 "presentation term factors are not in the positive-leading gauge")
        _require(all(value in (-1, 0, 1)
                     for factor in self.factors for value in factor),
                 "presentation factors are not integral sign vectors")
        _require(_factor_support_masks(self.factors)
                 == records[self.column_index].factor_support_masks,
                 "presentation factor support differs from its column")
        space = MatrixFormat(3, 3, 3).tensor_space(Z)
        expected = flatten_tensor_entries(
            RankOneTerm(space, self.factors).expand()
        )
        _require(expected == self.unsigned_entries and expected,
                 "presentation factors do not expand to their exact tensor")

    @classmethod
    def from_factors(
        cls, presentation_sign: int, column_index: int,
        factors: Sequence[Sequence[int]],
    ) -> "ExactPresentationTerm":
        supplied: FactorVectors = tuple(
            tuple(int(value) for value in factor) for factor in factors
        )  # type: ignore[assignment]
        extracted, canonical = _canonical_factor_gauge(supplied)
        space = MatrixFormat(3, 3, 3).tensor_space(Z)
        entries = flatten_tensor_entries(RankOneTerm(space, canonical).expand())
        return cls(presentation_sign * extracted, column_index, canonical, entries)

    @property
    def signed_entries(self) -> SparseEntries:
        return (self.unsigned_entries if self.presentation_sign == 1
                else negate_sparse(self.unsigned_entries))

    @property
    def side(self) -> str:
        return "target" if self.presentation_sign == 1 else "source"

    @property
    def exact_sha256(self) -> str:
        return sparse_digest(self.signed_entries)

    @property
    def canonical_key(self) -> tuple[object, ...]:
        return (
            self.presentation_sign, self.column_index, self.factors,
            self.unsigned_entries,
        )

    def with_presentation_sign(self, sign: int) -> "ExactPresentationTerm":
        return replace(self, presentation_sign=sign)

    def to_data(self) -> dict[str, object]:
        return {
            "presentation_sign": self.presentation_sign,
            "side": self.side,
            "column_index": self.column_index,
            "factors": [list(factor) for factor in self.factors],
            "unsigned_entries": [list(item) for item in self.unsigned_entries],
            "exact_sha256": self.exact_sha256,
        }


def _term_from_molecule_endpoint(endpoint: object) -> ExactPresentationTerm:
    return ExactPresentationTerm.from_factors(
        endpoint.presentation_sign, endpoint.column_index, endpoint.factors,
    )


def signed_atom_term(term: SignedMoveTerm) -> ExactPresentationTerm:
    """Recover one embedded signed summand from its literal factor masks."""

    _require(type(term) is SignedMoveTerm,
             "signed atom conversion requires a SignedMoveTerm")
    record = compile_columns()[term.column_index]
    factors = []
    for support, negative in zip(
        record.factor_support_masks, term.factor_negative_masks,
    ):
        _require(negative & ~support == 0,
                 "signed atom negates an entry outside its support")
        factors.append(tuple(
            0 if not ((support >> index) & 1)
            else (-1 if ((negative >> index) & 1) else 1)
            for index in range(9)
        ))
    return ExactPresentationTerm.from_factors(
        term.coefficient, term.column_index, factors,
    )


def _canonical_terms(
    supplied: Iterable[ExactPresentationTerm],
) -> tuple[ExactPresentationTerm, ...]:
    """Cancel exact opposite contributions and sort the retained multiset."""

    remaining: dict[SparseEntries, list[ExactPresentationTerm]] = defaultdict(list)
    for term in sorted(supplied, key=lambda item: item.canonical_key):
        opposite = negate_sparse(term.signed_entries)
        if remaining.get(opposite):
            remaining[opposite].pop(0)
            if not remaining[opposite]:
                del remaining[opposite]
        else:
            remaining[term.signed_entries].append(term)
    result = tuple(sorted(
        (term for values in remaining.values() for term in values),
        key=lambda item: item.canonical_key,
    ))
    _require(result, "open boundary normalization canceled every term")
    return result


def _declared_corners() -> tuple[
    tuple[tuple[int, int], tuple[int, int], tuple[int, int]], ...
]:
    output = [BASE_CORNER]
    for axis in range(3):
        for replacement in ((0, 2), (1, 2)):
            corner = list(BASE_CORNER)
            corner[axis] = replacement
            output.append(tuple(corner))
    result = tuple(output)
    _require(len(result) == len(set(result)) == PLAN14_DECLARED_CORNER_COUNT
             and all(corner in corners() for corner in result),
             "declared Plan-14 corner shell changed")
    _require(all(
        sum(pair == base for pair, base in zip(corner, BASE_CORNER)) == 2
        for corner in result[1:]
    ), "declared neighbour does not have overlap type 221")
    return result  # type: ignore[return-value]


DECLARED_CORNERS = _declared_corners()


@dataclass(frozen=True, slots=True, order=True)
class SubstitutionProvenance:
    source_corner_ordinal: int
    source_corner: tuple[tuple[int, int], tuple[int, int], tuple[int, int]]
    source_atom_index: int
    matched_atom_term_ordinal: int
    matched_endpoint_role: str
    match_orientation: int
    atom_relation_sha256: str

    def __post_init__(self) -> None:
        _require(0 <= self.source_corner_ordinal < len(DECLARED_CORNERS)
                 and self.source_corner
                 == DECLARED_CORNERS[self.source_corner_ordinal],
                 "substitution provenance has the wrong corner")
        _require(0 <= self.source_atom_index < PLAN14_ATOMS_PER_CORNER,
                 "substitution provenance has an invalid atom ordinal")
        _require(0 <= self.matched_atom_term_ordinal < 3,
                 "substitution provenance has an invalid endpoint ordinal")
        _require(self.matched_endpoint_role in {
            "seed_target", "goal_source_0", "goal_source_1",
        }, "substitution provenance has an unknown molecule endpoint")
        _require(self.match_orientation in (-1, 1),
                 "substitution orientation must be plus or minus one")

    def to_data(self) -> dict[str, object]:
        return {
            "source_corner_ordinal": self.source_corner_ordinal,
            "source_corner": [list(pair) for pair in self.source_corner],
            "source_atom_index": self.source_atom_index,
            "matched_atom_term_ordinal": self.matched_atom_term_ordinal,
            "matched_endpoint_role": self.matched_endpoint_role,
            "match_orientation": self.match_orientation,
            "atom_relation_sha256": self.atom_relation_sha256,
        }


@dataclass(frozen=True, slots=True)
class AtomSourceRecord:
    source_corner_ordinal: int
    source_corner: tuple[tuple[int, int], tuple[int, int], tuple[int, int]]
    source_atom_index: int
    columns: tuple[int, int, int]
    relation_sha256: str
    exact_endpoint_hit_count: int
    exact_reference_incidence_count: int
    support_only_reference_incidence_count: int

    def __post_init__(self) -> None:
        _require(self.source_corner == DECLARED_CORNERS[self.source_corner_ordinal],
                 "atom source record has the wrong declared corner")
        _require(0 <= self.source_atom_index < PLAN14_ATOMS_PER_CORNER,
                 "atom source record has an invalid local ordinal")
        _require(len(self.columns) == len(set(self.columns)) == 3,
                 "weight-three source atom has malformed columns")
        _require(0 <= self.exact_endpoint_hit_count <= 3
                 and self.exact_reference_incidence_count >= 0
                 and self.support_only_reference_incidence_count >= 0,
                 "atom source incidence counts are malformed")


@dataclass(frozen=True, slots=True)
class PresentationNode:
    """A primitive or canonical one-step presentation of one open boundary."""

    node_id: str
    molecule_ordinal: int
    molecule_id: str
    edge_distance: int
    goal_pair: tuple[int, int]
    origin: str
    terms: tuple[ExactPresentationTerm, ...]
    boundary_entries: SparseEntries
    provenances: tuple[SubstitutionProvenance, ...]
    coordinate_block_applicable: bool
    applicability_reason: str

    def __post_init__(self) -> None:
        molecules = open_seed_molecules()
        _require(0 <= self.molecule_ordinal < len(molecules)
                 and self.molecule_id
                 == molecules[self.molecule_ordinal].molecule_id,
                 "presentation node has a foreign molecule binding")
        molecule = molecules[self.molecule_ordinal]
        _require(self.edge_distance == molecule.edge_distance
                 and self.goal_pair == molecule.goal_pair,
                 "presentation node has wrong edge metadata")
        _require(self.origin in {"primitive", "one_step"},
                 "presentation node has an unknown origin")
        _require(self.terms == tuple(sorted(
            self.terms, key=lambda item: item.canonical_key,
        )), "presentation terms are not canonical")
        _require(add_sparse(*(term.signed_entries for term in self.terms))
                 == self.boundary_entries == molecule.boundary_entries,
                 "presentation node does not replay its literal boundary")
        _require((self.origin == "primitive" and not self.provenances)
                 or (self.origin == "one_step" and self.provenances
                     and self.provenances == tuple(sorted(set(self.provenances)))),
                 "presentation provenance is absent, duplicated, or reordered")
        expected_applicable, expected_reason = _coordinate_applicability(self.terms)
        _require((self.coordinate_block_applicable, self.applicability_reason)
                 == (expected_applicable, expected_reason),
                 "coordinate-block applicability was not derived literally")

    @property
    def source_terms(self) -> tuple[ExactPresentationTerm, ...]:
        return tuple(term for term in self.terms if term.presentation_sign == -1)

    @property
    def target_terms(self) -> tuple[ExactPresentationTerm, ...]:
        return tuple(term for term in self.terms if term.presentation_sign == 1)

    @property
    def source_cost(self) -> int:
        return len(self.source_terms)

    @property
    def target_cost(self) -> int:
        return len(self.target_terms)

    @property
    def deficit(self) -> int:
        return self.source_cost - self.target_cost

    @property
    def active_columns(self) -> tuple[int, ...]:
        return tuple(sorted({term.column_index for term in self.terms}))

    @property
    def junction_term_count(self) -> int:
        records = compile_columns()
        return sum(spatial_class(records[term.column_index]) == "junction"
                   for term in self.terms)

    @property
    def presentation_sha256(self) -> str:
        return stable_digest({
            "schema": "plan14_exact_open_presentation_v1",
            "molecule_id": self.molecule_id,
            "terms": [term.to_data() for term in self.terms],
            "boundary_sha256": sparse_digest(self.boundary_entries),
        })

    def to_data(self, *, include_provenance: bool = True) -> dict[str, object]:
        return {
            "node_id": self.node_id,
            "molecule_id": self.molecule_id,
            "edge_distance": self.edge_distance,
            "goal_pair": list(self.goal_pair),
            "origin": self.origin,
            "source_cost": self.source_cost,
            "target_cost": self.target_cost,
            "deficit": self.deficit,
            "terms": [term.to_data() for term in self.terms],
            "boundary_sha256": sparse_digest(self.boundary_entries),
            "junction_term_count": self.junction_term_count,
            "coordinate_block_applicable": self.coordinate_block_applicable,
            "applicability_reason": self.applicability_reason,
            "provenance_count": len(self.provenances),
            "provenances": ([item.to_data() for item in self.provenances]
                            if include_provenance else []),
            "presentation_sha256": self.presentation_sha256,
        }


@lru_cache(maxsize=1)
def _coordinate_root_terms() -> Mapping[int, ExactPresentationTerm]:
    fixture = block26_u3_fixture()
    output = {}
    for column, term in zip(fixture.indices, fixture.decomposition.terms):
        row = ExactPresentationTerm.from_factors(1, column, term.factors)
        output[column] = row
    _require(len(output) == 26, "coordinate block root changed")
    return output


def _coordinate_applicability(
    terms: Sequence[ExactPresentationTerm],
) -> tuple[bool, str]:
    """Test whether the oriented arrow can be applied to coordinate block-26."""

    root = _coordinate_root_terms()
    source = tuple(term for term in terms if term.presentation_sign == -1)
    target = tuple(term for term in terms if term.presentation_sign == 1)
    if len({term.column_index for term in source}) != len(source):
        return False, "duplicate_source_column"
    if len({term.column_index for term in target}) != len(target):
        return False, "duplicate_target_column"
    for term in source:
        live = root.get(term.column_index)
        if live is None or live.unsigned_entries != term.unsigned_entries:
            return False, "oriented_source_absent_from_coordinate_block"
        if spatial_class(compile_columns()[term.column_index]) == "pure":
            return False, "fixed_anchor_source_forbidden"
    removed = {term.column_index for term in source}
    untouched = set(root) - removed
    for term in target:
        if term.column_index in untouched:
            return False, "target_collision_with_untouched_block"
    return True, "applicable"


def _atom_terms(move: EmbeddedNullMove) -> tuple[ExactPresentationTerm, ...]:
    _require(type(move) is EmbeddedNullMove and len(move.signed_terms) == 3,
             "declared atom lacks its three exact signed terms")
    result = tuple(signed_atom_term(term) for term in move.signed_terms)
    _require(not add_sparse(*(term.signed_entries for term in result)),
             "embedded weight-three atom has nonzero integer boundary")
    return result


def _atom_relation_digest(terms: Sequence[ExactPresentationTerm]) -> str:
    return stable_digest({
        "schema": "plan14_embedded_signed_weight3_relation_v1",
        "terms": [term.to_data() for term in terms],
    })


def _primitive_terms(
    molecule: OpenSeedMolecule,
) -> tuple[ExactPresentationTerm, ...]:
    result = _canonical_terms(
        _term_from_molecule_endpoint(endpoint) for endpoint in molecule.endpoints
    )
    _require(len(result) == 3, "primitive open molecule normalized unexpectedly")
    return result


def _substitute(
    molecule: OpenSeedMolecule,
    endpoint_role: str,
    atom_terms: Sequence[ExactPresentationTerm],
    matched_atom_term_ordinal: int,
    match_orientation: int,
) -> tuple[ExactPresentationTerm, ...]:
    """Apply ``r=x`` or ``r=-x`` and replay the same open boundary."""

    _require(match_orientation in (-1, 1), "invalid endpoint orientation")
    endpoint = molecule.endpoint_by_role(endpoint_role)
    old = _term_from_molecule_endpoint(endpoint)
    matched = atom_terms[matched_atom_term_ordinal]
    _require(matched.signed_entries
             == (old.signed_entries if match_orientation == 1
                 else negate_sparse(old.signed_entries)),
             "atom endpoint does not match the requested oriented endpoint")
    replacement_sign = -match_orientation
    supplied = [
        _term_from_molecule_endpoint(item)
        for item in molecule.endpoints if item.role != endpoint_role
    ]
    supplied.extend(
        term.with_presentation_sign(term.presentation_sign * replacement_sign)
        for ordinal, term in enumerate(atom_terms)
        if ordinal != matched_atom_term_ordinal
    )
    result = _canonical_terms(supplied)
    _require(add_sparse(*(term.signed_entries for term in result))
             == molecule.boundary_entries,
             "one-step substitution changed the exact open boundary")
    return result


@dataclass(frozen=True, slots=True)
class AtomShell:
    sources: tuple[AtomSourceRecord, ...]
    primitive_nodes: tuple[PresentationNode, ...]
    variant_nodes: tuple[PresentationNode, ...]
    exact_reference_incidence_count: int
    support_reference_incidence_count: int
    support_only_reference_incidence_count: int
    exact_endpoint_occurrence_count: int
    exact_endpoint_replay_count: int
    source_relation_count: int
    distinct_global_relation_count: int
    exact_by_atom_profile: tuple[tuple[str, int], ...]
    support_only_by_atom_profile: tuple[tuple[str, int], ...]
    exact_by_edge_curvature: tuple[tuple[tuple[int, int], int], ...]
    support_only_by_edge_curvature: tuple[tuple[tuple[int, int], int], ...]
    exact_by_endpoint_role: tuple[tuple[str, int], ...]
    support_only_by_endpoint_role: tuple[tuple[str, int], ...]
    variant_status: str
    first_unretained_variant: tuple[str, tuple[object, ...]] | None

    def __post_init__(self) -> None:
        _require(len(self.sources) == self.source_relation_count
                 == PLAN14_SOURCE_ATOM_COUNT,
                 "atom shell did not preserve all source provenance")
        _require(len(self.primitive_nodes) == len(open_seed_molecules()) == 531,
                 "atom shell primitive population changed")
        _require(self.exact_endpoint_replay_count == PLAN14_ATOM_ENDPOINT_COUNT,
                 "atom shell endpoint replay count changed")
        _require(self.exact_reference_incidence_count >= 0
                 and self.support_reference_incidence_count
                 == (self.exact_reference_incidence_count
                     + self.support_only_reference_incidence_count),
                 "exact/support-only incidence partition is malformed")
        _require(self.variant_status in {"complete", "unknown_node_cap"},
                 "atom shell has an unknown completion state")
        _require((self.variant_status == "complete")
                 == (self.first_unretained_variant is None),
                 "atom shell frontier/status disagree")
        _require(sum(count for _, count in self.exact_by_atom_profile)
                 == sum(count for _, count in self.exact_by_edge_curvature)
                 == sum(count for _, count in self.exact_by_endpoint_role)
                 == self.exact_reference_incidence_count,
                 "exact endpoint cross-tabs do not conserve incidences")
        _require(sum(count for _, count in self.support_only_by_atom_profile)
                 == sum(count for _, count in self.support_only_by_edge_curvature)
                 == sum(count for _, count in self.support_only_by_endpoint_role)
                 == self.support_only_reference_incidence_count,
                 "support-only endpoint cross-tabs do not conserve incidences")

    @property
    def all_nodes(self) -> tuple[PresentationNode, ...]:
        return self.primitive_nodes + self.variant_nodes

    @property
    def coordinate_applicable_nodes(self) -> tuple[PresentationNode, ...]:
        return tuple(node for node in self.all_nodes
                     if node.coordinate_block_applicable)

    @property
    def summary_sha256(self) -> str:
        return stable_digest(self.to_data(include_sources=False))

    def to_data(self, *, include_sources: bool = False) -> dict[str, object]:
        corner_sources = Counter(row.source_corner_ordinal for row in self.sources)
        corner_atom_hits = Counter(
            row.source_corner_ordinal for row in self.sources
            if row.exact_endpoint_hit_count
        )
        corner_endpoint_hits = Counter()
        corner_exact_refs = Counter()
        corner_support_only = Counter()
        for row in self.sources:
            corner_endpoint_hits[row.source_corner_ordinal] += row.exact_endpoint_hit_count
            corner_exact_refs[row.source_corner_ordinal] += row.exact_reference_incidence_count
            corner_support_only[row.source_corner_ordinal] += (
                row.support_only_reference_incidence_count
            )
        origins = Counter(node.origin for node in self.all_nodes)
        costs = Counter((node.source_cost, node.target_cost)
                        for node in self.variant_nodes)
        reasons = Counter(node.applicability_reason for node in self.all_nodes)
        junctions = Counter(node.junction_term_count for node in self.variant_nodes)
        provenance_count = sum(len(node.provenances) for node in self.variant_nodes)
        result: dict[str, object] = {
            "kind": "plan14_complete_one_step_atom_shell",
            "declared_corners": [[list(pair) for pair in corner]
                                 for corner in DECLARED_CORNERS],
            "source_atom_count": self.source_relation_count,
            "atoms_per_corner": dict(sorted(corner_sources.items())),
            "atom_endpoint_replay_count": self.exact_endpoint_replay_count,
            "all_source_relations_zero_over_Z": True,
            "distinct_global_relation_count": self.distinct_global_relation_count,
            "atom_relations_with_exact_hit_by_corner": dict(sorted(
                corner_atom_hits.items()
            )),
            "atom_endpoint_hits_by_corner": dict(sorted(
                corner_endpoint_hits.items()
            )),
            "exact_reference_incidences_by_corner": dict(sorted(
                corner_exact_refs.items()
            )),
            "support_only_reference_incidences_by_corner": dict(sorted(
                corner_support_only.items()
            )),
            "exact_reference_incidence_count": self.exact_reference_incidence_count,
            "support_reference_incidence_count": self.support_reference_incidence_count,
            "support_only_reference_incidence_count": (
                self.support_only_reference_incidence_count
            ),
            "exact_reference_incidences_by_atom_profile": dict(
                self.exact_by_atom_profile
            ),
            "support_only_reference_incidences_by_atom_profile": dict(
                self.support_only_by_atom_profile
            ),
            "exact_reference_incidences_by_edge_curvature": {
                f"distance_{distance}/curvature_{curvature}": count
                for (distance, curvature), count in self.exact_by_edge_curvature
            },
            "support_only_reference_incidences_by_edge_curvature": {
                f"distance_{distance}/curvature_{curvature}": count
                for (distance, curvature), count
                in self.support_only_by_edge_curvature
            },
            "exact_reference_incidences_by_endpoint_role": dict(
                self.exact_by_endpoint_role
            ),
            "support_only_reference_incidences_by_endpoint_role": dict(
                self.support_only_by_endpoint_role
            ),
            "exact_endpoint_occurrence_count": self.exact_endpoint_occurrence_count,
            "primitive_node_count": len(self.primitive_nodes),
            "canonical_variant_count": len(self.variant_nodes),
            "node_origin_counts": dict(sorted(origins.items())),
            "raw_variant_provenance_count": provenance_count,
            "variant_cost_pair_counts": {
                f"{source}_to_{target}": count
                for (source, target), count in sorted(costs.items())
            },
            "variant_junction_term_counts": dict(sorted(junctions.items())),
            "junction_bearing_variant_count": sum(
                node.junction_term_count > 0 for node in self.variant_nodes
            ),
            "coordinate_applicability_reasons": dict(sorted(reasons.items())),
            "coordinate_applicable_node_count": len(self.coordinate_applicable_nodes),
            "coordinate_applicable_junction_node_count": sum(
                node.junction_term_count > 0
                for node in self.coordinate_applicable_nodes
            ),
            "variant_status": self.variant_status,
            "first_unretained_variant": self.first_unretained_variant,
            "exact_signed_equality_is_applicability_gate": True,
            "support_only_promoted": False,
            "weight_four_or_native_u3_complete": False,
        }
        if include_sources:
            result["sources"] = [
                {
                    "source_corner_ordinal": row.source_corner_ordinal,
                    "source_atom_index": row.source_atom_index,
                    "columns": list(row.columns),
                    "relation_sha256": row.relation_sha256,
                    "exact_endpoint_hit_count": row.exact_endpoint_hit_count,
                    "exact_reference_incidence_count": (
                        row.exact_reference_incidence_count
                    ),
                    "support_only_reference_incidence_count": (
                        row.support_only_reference_incidence_count
                    ),
                }
                for row in self.sources
            ]
        return result


def _primitive_node(
    molecule_ordinal: int, molecule: OpenSeedMolecule,
) -> PresentationNode:
    terms = _primitive_terms(molecule)
    applicable, reason = _coordinate_applicability(terms)
    return PresentationNode(
        node_id=f"P-{molecule.molecule_id}",
        molecule_ordinal=molecule_ordinal,
        molecule_id=molecule.molecule_id,
        edge_distance=molecule.edge_distance,
        goal_pair=molecule.goal_pair,
        origin="primitive",
        terms=terms,
        boundary_entries=molecule.boundary_entries,
        provenances=(),
        coordinate_block_applicable=applicable,
        applicability_reason=reason,
    )


@lru_cache(maxsize=1)
def compile_atom_shell() -> AtomShell:
    """Compile the complete 21,000-source exact one-step Plan-14 shell."""

    molecules = open_seed_molecules()
    exact_index = exact_endpoint_index()
    support_index = support_endpoint_index()
    primitive_nodes = tuple(
        _primitive_node(ordinal, molecule)
        for ordinal, molecule in enumerate(molecules)
    )

    sources: list[AtomSourceRecord] = []
    # (molecule ordinal, canonical term multiset) -> terms/provenance
    variants: dict[
        tuple[int, str],
        tuple[tuple[ExactPresentationTerm, ...], list[SubstitutionProvenance]],
    ] = {}
    distinct_relations: set[str] = set()
    exact_reference_count = 0
    support_reference_count = 0
    support_only_count = 0
    exact_endpoint_occurrences = 0
    endpoint_replays = 0
    first_unretained: tuple[str, tuple[object, ...]] | None = None
    exact_by_atom_profile: Counter[str] = Counter()
    support_only_by_atom_profile: Counter[str] = Counter()
    exact_by_edge_curvature: Counter[tuple[int, int]] = Counter()
    support_only_by_edge_curvature: Counter[tuple[int, int]] = Counter()
    exact_by_endpoint_role: Counter[str] = Counter()
    support_only_by_endpoint_role: Counter[str] = Counter()

    for corner_ordinal, corner in enumerate(DECLARED_CORNERS):
        for atom_index in range(PLAN14_ATOMS_PER_CORNER):
            move = embedded_move(corner, atom_index, include_signed=True)
            atom_terms = _atom_terms(move)
            relation_sha256 = _atom_relation_digest(atom_terms)
            distinct_relations.add(relation_sha256)
            atom_profile = "/".join(sorted(
                compile_columns()[term.column_index].profile
                for term in atom_terms
            ))
            atom_exact_endpoint_hits = 0
            atom_exact_refs = 0
            atom_support_only_refs = 0

            for atom_term_ordinal, atom_term in enumerate(atom_terms):
                endpoint_replays += 1
                _require(endpoint_replays <= MAX_EXACT_ENDPOINT_REPLAYS,
                         "declared exact endpoint replay ceiling was exceeded")
                positive_refs = exact_index.get(atom_term.signed_entries, ())
                negative_refs = exact_index.get(
                    negate_sparse(atom_term.signed_entries), (),
                )
                exact_refs = tuple(
                    (reference, orientation)
                    for orientation, references in (
                        (1, positive_refs), (-1, negative_refs),
                    )
                    for reference in references
                )
                exact_ref_keys = {
                    (reference.molecule_ordinal, reference.endpoint_role)
                    for reference, _ in exact_refs
                }
                support_refs = support_index.get(atom_term.column_index, ())
                support_only_refs = tuple(
                    reference for reference in support_refs
                    if (reference.molecule_ordinal, reference.endpoint_role)
                    not in exact_ref_keys
                )
                _require(all(reference.column_index == atom_term.column_index
                             for reference, _ in exact_refs)
                         and all(reference.column_index == atom_term.column_index
                                 for reference in support_only_refs),
                         "endpoint incidence changed its dictionary support")
                exact_reference_count += len(exact_refs)
                support_reference_count += len(support_refs)
                support_only_count += len(support_only_refs)
                atom_exact_refs += len(exact_refs)
                atom_support_only_refs += len(support_only_refs)
                if exact_refs:
                    atom_exact_endpoint_hits += 1
                    exact_endpoint_occurrences += 1

                for reference, orientation in exact_refs:
                    molecule = molecules[reference.molecule_ordinal]
                    exact_by_atom_profile[atom_profile] += 1
                    exact_by_edge_curvature[
                        (molecule.edge_distance, molecule.curvature)
                    ] += 1
                    exact_by_endpoint_role[reference.endpoint_role] += 1
                    terms = _substitute(
                        molecule, reference.endpoint_role, atom_terms,
                        atom_term_ordinal, orientation,
                    )
                    term_digest = stable_digest({
                        "schema": "plan14_canonical_term_multiset_key_v1",
                        "terms": [term.to_data() for term in terms],
                    })
                    key = (reference.molecule_ordinal, term_digest)
                    provenance = SubstitutionProvenance(
                        corner_ordinal, corner, atom_index,
                        atom_term_ordinal, reference.endpoint_role,
                        orientation, relation_sha256,
                    )
                    if key in variants:
                        old_terms, old_provenance = variants[key]
                        _require(old_terms == terms,
                                 "canonical variant key has inconsistent terms")
                        old_provenance.append(provenance)
                    elif len(variants) < MAX_RETAINED_CANONICAL_NODES:
                        variants[key] = (terms, [provenance])
                    elif first_unretained is None:
                        first_unretained = (molecule.molecule_id, (key[1],))

                for reference in support_only_refs:
                    molecule = molecules[reference.molecule_ordinal]
                    support_only_by_atom_profile[atom_profile] += 1
                    support_only_by_edge_curvature[
                        (molecule.edge_distance, molecule.curvature)
                    ] += 1
                    support_only_by_endpoint_role[reference.endpoint_role] += 1

            sources.append(AtomSourceRecord(
                corner_ordinal, corner, atom_index, move.columns,
                relation_sha256, atom_exact_endpoint_hits,
                atom_exact_refs, atom_support_only_refs,
            ))

    _require(len(sources) == PLAN14_SOURCE_ATOM_COUNT
             and endpoint_replays == PLAN14_ATOM_ENDPOINT_COUNT,
             "declared atom shell source/endpoint coverage changed")
    _require(support_reference_count == exact_reference_count + support_only_count,
             "support-only incidences do not complement exact incidences")

    variant_nodes = []
    for (molecule_ordinal, _), (terms, provenance) in sorted(
        variants.items(), key=lambda item: item[0],
    ):
        molecule = molecules[molecule_ordinal]
        canonical_provenance = tuple(sorted(set(provenance)))
        digest = stable_digest({
            "schema": "plan14_variant_node_id_v1",
            "molecule_id": molecule.molecule_id,
            "terms": [term.to_data() for term in terms],
        })
        applicable, reason = _coordinate_applicability(terms)
        variant_nodes.append(PresentationNode(
            node_id=f"V-{digest}",
            molecule_ordinal=molecule_ordinal,
            molecule_id=molecule.molecule_id,
            edge_distance=molecule.edge_distance,
            goal_pair=molecule.goal_pair,
            origin="one_step",
            terms=terms,
            boundary_entries=molecule.boundary_entries,
            provenances=canonical_provenance,
            coordinate_block_applicable=applicable,
            applicability_reason=reason,
        ))
    variant_nodes_tuple = tuple(sorted(variant_nodes, key=lambda row: row.node_id))
    _require(len({row.node_id for row in variant_nodes_tuple})
             == len(variant_nodes_tuple), "variant node digest collision")

    return AtomShell(
        sources=tuple(sources),
        primitive_nodes=primitive_nodes,
        variant_nodes=variant_nodes_tuple,
        exact_reference_incidence_count=exact_reference_count,
        support_reference_incidence_count=support_reference_count,
        support_only_reference_incidence_count=support_only_count,
        exact_endpoint_occurrence_count=exact_endpoint_occurrences,
        exact_endpoint_replay_count=endpoint_replays,
        source_relation_count=len(sources),
        distinct_global_relation_count=len(distinct_relations),
        exact_by_atom_profile=tuple(sorted(exact_by_atom_profile.items())),
        support_only_by_atom_profile=tuple(sorted(
            support_only_by_atom_profile.items()
        )),
        exact_by_edge_curvature=tuple(sorted(exact_by_edge_curvature.items())),
        support_only_by_edge_curvature=tuple(sorted(
            support_only_by_edge_curvature.items()
        )),
        exact_by_endpoint_role=tuple(sorted(exact_by_endpoint_role.items())),
        support_only_by_endpoint_role=tuple(sorted(
            support_only_by_endpoint_role.items()
        )),
        variant_status=("complete" if first_unretained is None
                        else "unknown_node_cap"),
        first_unretained_variant=first_unretained,
    )


def atom_shell_report() -> dict[str, object]:
    shell = compile_atom_shell()
    payload = {
        **shell.to_data(),
        "junction_stabilizer_action": junction_stabilizer_action_report(),
        "summary_sha256": shell.summary_sha256,
    }
    return {
        **payload,
        "report_sha256": stable_digest({
            "schema": "plan14_atom_shell_report_v1", "payload": payload,
        }),
    }


def _presentation_action_key(
    node: PresentationNode,
    cell_permutation: Sequence[int] | None = None,
) -> tuple[tuple[int, int], tuple[SparseEntries, ...]]:
    permutation = tuple(range(729)) if cell_permutation is None else tuple(
        cell_permutation
    )
    _require(len(permutation) == 729
             and len(set(permutation)) == len(permutation),
             "presentation action needs a 729-cell permutation")
    goals = tuple(sorted(permutation[goal] for goal in node.goal_pair))
    terms = tuple(sorted(
        tuple(sorted((permutation[cell], coefficient)
                     for cell, coefficient in term.signed_entries))
        for term in node.terms
    ))
    return goals, terms  # type: ignore[return-value]


@lru_cache(maxsize=1)
def junction_stabilizer_action_report() -> dict[str, object]:
    """Measure, without assuming, closure under the exact anchor stabilizer."""

    from u3_deficit_atlas import exact_anchor_stabilizer

    shell = compile_atom_shell()
    junction_nodes = tuple(sorted(
        (node for node in shell.variant_nodes if node.junction_term_count),
        key=lambda node: node.node_id,
    ))
    group = exact_anchor_stabilizer()
    junction_lookup = {
        _presentation_action_key(node): ordinal
        for ordinal, node in enumerate(junction_nodes)
    }
    all_variant_lookup = {
        _presentation_action_key(node): node.node_id
        for node in shell.variant_nodes
    }
    _require(len(junction_nodes) == len(junction_lookup) == 24
             and len(group) == 6,
             "junction subset or exact anchor stabilizer changed")

    parent = list(range(len(junction_nodes)))

    def find(value: int) -> int:
        while parent[value] != value:
            parent[value] = parent[parent[value]]
            value = parent[value]
        return value

    def union(left: int, right: int) -> None:
        left, right = find(left), find(right)
        if left != right:
            parent[right] = left

    inside = 0
    elsewhere = 0
    outside = 0
    inside_keys = set()
    elsewhere_keys = set()
    outside_keys = set()
    escaping_sources = set()
    for source_ordinal, node in enumerate(junction_nodes):
        for element in group:
            key = _presentation_action_key(node, element.cell_permutation())
            target = junction_lookup.get(key)
            if target is not None:
                inside += 1
                inside_keys.add(key)
                union(source_ordinal, target)
            elif key in all_variant_lookup:
                elsewhere += 1
                elsewhere_keys.add(key)
                escaping_sources.add(source_ordinal)
            else:
                outside += 1
                outside_keys.add(key)
                escaping_sources.add(source_ordinal)
    attempts = len(junction_nodes) * len(group)
    _require(inside + elsewhere + outside == attempts,
             "junction stabilizer action accounting changed")
    invariant = inside == attempts
    partial_components = tuple(sorted(Counter(
        find(ordinal) for ordinal in range(len(junction_nodes))
    ).values(), reverse=True))
    return {
        "action": "exact_signed_anchor_point_stabilizer_on_literal_signed_presentations",
        "active_stabilizer_order": len(group),
        "declared_junction_node_count": len(junction_nodes),
        "exact_action_attempt_count": attempts,
        "image_in_declared_subset_count": inside,
        "image_elsewhere_in_one_step_atlas_count": elsewhere,
        "image_outside_one_step_atlas_count": outside,
        "distinct_images_in_declared_subset_count": len(inside_keys),
        "distinct_images_elsewhere_in_one_step_atlas_count": len(elsewhere_keys),
        "distinct_images_outside_one_step_atlas_count": len(outside_keys),
        "distinct_stabilizer_saturation_size": len(
            inside_keys | elsewhere_keys | outside_keys
        ),
        "source_nodes_with_escape_count": len(escaping_sources),
        "declared_subset_invariant": invariant,
        "orbit_sizes": list(partial_components) if invariant else [],
        "partial_internal_component_sizes": (
            [] if invariant else list(partial_components)
        ),
        "nonclosed_subset_called_orbit": False,
    }


__all__ = [
    "DECLARED_CORNERS", "MAX_EXACT_ENDPOINT_REPLAYS",
    "MAX_RETAINED_CANONICAL_NODES", "PLAN14_ATOM_ENDPOINT_COUNT",
    "PLAN14_ATOMS_PER_CORNER", "PLAN14_DECLARED_CORNER_COUNT",
    "PLAN14_SOURCE_ATOM_COUNT", "AtomShell", "AtomSourceRecord",
    "ExactPresentationTerm", "Plan14AtomError", "PresentationNode",
    "SubstitutionProvenance", "atom_shell_report", "compile_atom_shell",
    "junction_stabilizer_action_report", "signed_atom_term",
]
