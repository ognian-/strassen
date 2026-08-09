#!/usr/bin/env python3
"""Bounded exact-Q V1 wiring diagrams for Plan-5 Phase 5.

The V1 construction is presentation-relative and follows the cancelled-face
virtual route of Plan 2.  A Brent slot is one strand/fatgraph vertex.  A
four-valent virtual crossing is created only when two slots contain the same
expanded tensor coordinate with exactly opposite rational coefficients.

Repeated incidences are paired deterministically, without reuse, inside each
equal-magnitude coefficient bucket.  Collective cancellations using unequal
magnitudes are deliberately outside V1 pairwise-crossing semantics.  Nothing
in this module assigns a presentation-independent knot or link class.
"""

from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
from hashlib import sha256
from itertools import product
import json
from math import gcd
from pathlib import Path
from random import Random
import re

from brent import naive_decomposition, strassen_decomposition
from exact_linalg import BaseRing, Q
from gadget_prop import IMPLEMENTED_REWRITE_KINDS
from tensor_scheme import (
    Decomposition,
    FactorSpace,
    MatrixFormat,
    RankOneTerm,
    TensorSpace,
)


DIAGRAM_FAMILY = "presentation-relative virtual wiring constructor"
DIAGRAM_SCHEMA = "P5-WIRING-DIAGRAM-V1"
COVERAGE_SCHEMA = "P5-COVERAGE-LEDGER-V1"
CHART_FORMAT = MatrixFormat(2, 2, 2)
CHART_DIMENSIONS = (4, 4, 4)
MAX_DIAGRAM_TERMS = 64
MAX_SCALAR_BITS = 256
MAX_EXPANDED_COEFFICIENT_BITS = 3 * MAX_SCALAR_BITS
MAX_IDENTIFIER_LENGTH = 96
MAX_SHARED_FACE_INCIDENCES = 200_000
PRODUCTION_PRESENTATION_CAP = 128
CONSTRUCTOR_CAP_CONTRACT = (
    "Phase-5 preregistered constructor execution cap: admit at most 128 "
    "presentations; preflight witness 129 is not admitted; every unresolved "
    "branch and frontier is ledgered exactly."
)
RANDOM_FIXTURE_COUNT = 24
RANDOM_FIXTURE_SEED = 0x503505
CONSTRUCTOR_BRANCHES = (
    "STRANDS",
    "FOUR-VALENT-CROSSINGS",
    "ROTATION-SYSTEM",
    "SIGN-DATA",
    "PD-EXPORT",
)
VIRTUAL_SEMANTICS = "apex-projected cancelled face in the orientation double cover"
PAIRING_CONVENTION = (
    "For each exact expanded tensor coordinate over Q, sort slot IDs within "
    "each positive/negative equal-magnitude bucket and pair them one-to-one "
    "without reuse; unmatched and collective unequal cancellations create no "
    "V1 crossing."
)
SHA256_RE = re.compile(r"^[0-9a-f]{64}$")


class WiringDiagramError(ValueError):
    """A source presentation, typed diagram, or resource contract is invalid."""


def require(condition: bool, message: str) -> None:
    if not condition:
        raise WiringDiagramError(message)


def canonical_json_bytes(value: object) -> bytes:
    return (json.dumps(value, ensure_ascii=True, sort_keys=False, indent=2)
            + "\n").encode("ascii")


def _strict_int(value: object, label: str, *, lower: int = 0,
                upper: int | None = None) -> int:
    require(type(value) is int and value >= lower,
            f"{label} must be an exact integer >= {lower}")
    if upper is not None:
        require(value <= upper, f"{label} exceeds its hard ceiling")
    return value


def _strict_text(value: object, label: str, *, maximum: int = MAX_IDENTIFIER_LENGTH) -> str:
    require(type(value) is str and value == value.strip() and bool(value)
            and len(value) <= maximum,
            f"{label} must be bounded normalized exact text")
    return value


def _bounded_fraction(value: object, label: str) -> Fraction:
    require(type(value) in (int, Fraction),
            f"{label} must be an exact rational primitive")
    if type(value) is int:
        numerator = value
        denominator = 1
    else:
        numerator = value.numerator
        denominator = value.denominator
    require(type(numerator) is int and type(denominator) is int
            and denominator > 0
            and abs(numerator).bit_length() <= MAX_SCALAR_BITS
            and denominator.bit_length() <= MAX_SCALAR_BITS,
            f"{label} exceeds the {MAX_SCALAR_BITS}-bit rational admission cap")
    return Fraction(numerator, denominator)


def _scalar_data(value: object) -> dict[str, int]:
    fraction = _bounded_fraction(value, "factor scalar")
    return {"numerator": fraction.numerator, "denominator": fraction.denominator}


def _admit_source_impl(source: object) -> Decomposition:
    # Exact-type gates precede every ring operation, equality, and serializer.
    require(type(source) is Decomposition,
            "diagram source must be an exact Decomposition")
    raw_space = source.space
    require(type(raw_space) is TensorSpace,
            "diagram source has noncanonical tensor-space storage")
    raw_ring = raw_space.ring
    require(type(raw_ring) is BaseRing,
            "diagram source ring must be an exact BaseRing")
    require(type(raw_ring.kind) is str and raw_ring.kind == "Q"
            and raw_ring.modulus is None,
            "V1 is restricted to the exact rational Q chart")

    trusted_space = CHART_FORMAT.tensor_space(Q)
    require(type(raw_space.name) is str
            and raw_space.name == trusted_space.name
            and type(raw_space.factors) is tuple
            and len(raw_space.factors) == len(trusted_space.factors),
            "V1 accepts only the declared <2,2,2> coordinate chart")
    for index, (raw_factor, expected_factor) in enumerate(
            zip(raw_space.factors, trusted_space.factors)):
        require(type(raw_factor) is FactorSpace
                and type(raw_factor.name) is str
                and raw_factor.name == expected_factor.name
                and type(raw_factor.basis) is tuple
                and len(raw_factor.basis) == len(expected_factor.basis)
                and all(type(label) is str for label in raw_factor.basis)
                and raw_factor.basis == expected_factor.basis,
                f"tensor factor {index} differs from the declared chart")

    raw_terms = source.terms
    require(type(raw_terms) is tuple,
            "diagram source terms must use exact tuple storage")
    _strict_int(len(raw_terms), "diagram term count", lower=1,
                upper=MAX_DIAGRAM_TERMS)
    require(all(type(term) is RankOneTerm for term in raw_terms),
            "diagram source terms must be exact RankOneTerm values")
    trusted_terms: list[RankOneTerm] = []
    for term_index, raw_term in enumerate(raw_terms):
        require(raw_term.space is raw_space,
                f"term {term_index} is not stored in the source tensor space")
        raw_factors = raw_term.factors
        require(type(raw_factors) is tuple and len(raw_factors) == 3,
                f"term {term_index} has malformed factor storage")
        trusted_factors: list[tuple[Fraction, ...]] = []
        for side_index, (raw_factor, dimension) in enumerate(
                zip(raw_factors, CHART_DIMENSIONS)):
            require(type(raw_factor) is tuple and len(raw_factor) == dimension,
                    f"term {term_index} factor {side_index} has the wrong shape")
            trusted_factors.append(tuple(
                _bounded_fraction(value,
                                  f"term {term_index} factor {side_index} scalar")
                for value in raw_factor
            ))
        trusted_terms.append(RankOneTerm(trusted_space, tuple(trusted_factors)))
    trusted = Decomposition(trusted_space, tuple(trusted_terms))
    require(trusted.is_nonzero_presentation,
            "diagram source must lie in the nonzero-term locus")
    return trusted


def _normalize_public_error(function):
    """Normalize malformed public inputs without swallowing process exits."""
    def wrapped(*args, **kwargs):
        try:
            return function(*args, **kwargs)
        except WiringDiagramError:
            raise
        except Exception as exc:
            raise WiringDiagramError(
                f"malformed wiring-diagram input: {type(exc).__name__}") from exc
    return wrapped


@_normalize_public_error
def _admit_source(source: object) -> Decomposition:
    return _admit_source_impl(source)


def presentation_data(source: object) -> dict[str, object]:
    decomposition = _admit_source(source)
    return {
        "matrix_format": CHART_FORMAT.to_json(),
        "base_ring": {"kind": "Q", "modulus": None},
        "ordered_terms": [
            [[_scalar_data(value) for value in factor]
             for factor in term.factors]
            for term in decomposition.terms
        ],
    }


def presentation_sha256(source: object) -> str:
    return sha256(canonical_json_bytes(presentation_data(source))).hexdigest()


@dataclass(frozen=True)
class StrandComponent:
    component_id: str
    term_index: int
    crossing_order: tuple[str, ...]
    arc_labels: tuple[int, ...]


@dataclass(frozen=True)
class RationalCoefficient:
    numerator: int
    denominator: int

    @classmethod
    def from_fraction(cls, value: Fraction) -> "RationalCoefficient":
        return cls(value.numerator, value.denominator)


@dataclass(frozen=True)
class FourValentCrossing:
    crossing_id: str
    component_pair: tuple[str, str]
    ports: tuple[int, int, int, int]
    crossing_kind: str
    over_under: str
    virtual_semantics: str


@dataclass(frozen=True)
class FatgraphVertex:
    vertex_id: str
    cyclic_order: tuple[str, ...]


@dataclass(frozen=True)
class SignedSharedFace:
    edge_id: str
    endpoints: tuple[str, str]
    tensor_coordinate: tuple[int, int, int]
    coefficient_witnesses: tuple[RationalCoefficient, RationalCoefficient]
    cover_sheets: tuple[int, int]
    incidence_signs: tuple[int, int]


@dataclass(frozen=True)
class PDEntry:
    crossing_id: str
    arcs: tuple[int, int, int, int]
    crossing_kind: str


@dataclass(frozen=True)
class WiringDiagram:
    schema: str
    source_sha256: str
    crossing_semantics: str
    strands: tuple[StrandComponent, ...]
    crossings: tuple[FourValentCrossing, ...]
    vertices: tuple[FatgraphVertex, ...]
    signed_faces: tuple[SignedSharedFace, ...]
    pd_code: tuple[PDEntry, ...]

    def to_data(self) -> dict[str, object]:
        verify_wiring_diagram_shape(self)
        return {
            "schema": self.schema,
            "source_sha256": self.source_sha256,
            "base_ring_locus": "Q",
            "crossing_semantics": self.crossing_semantics,
            "pairing_convention": PAIRING_CONVENTION,
            "strand_components": [
                {
                    "component_id": strand.component_id,
                    "term_index": strand.term_index,
                    "crossing_order": list(strand.crossing_order),
                    "arc_labels": list(strand.arc_labels),
                } for strand in self.strands
            ],
            "four_valent_crossings": [
                {
                    "crossing_id": crossing.crossing_id,
                    "component_pair": list(crossing.component_pair),
                    "ports": list(crossing.ports),
                    "crossing_kind": crossing.crossing_kind,
                    "over_under": crossing.over_under,
                    "virtual_semantics": crossing.virtual_semantics,
                } for crossing in self.crossings
            ],
            "rotation_system": [
                {"vertex_id": vertex.vertex_id,
                 "cyclic_order": list(vertex.cyclic_order)}
                for vertex in self.vertices
            ],
            "signed_shared_face_incidences": [
                {
                    "edge_id": edge.edge_id,
                    "endpoints": list(edge.endpoints),
                    "tensor_coordinate": list(edge.tensor_coordinate),
                    "coefficient_witnesses": [
                        {"numerator": coefficient.numerator,
                         "denominator": coefficient.denominator}
                        for coefficient in edge.coefficient_witnesses
                    ],
                    "cover_sheets": list(edge.cover_sheets),
                    "incidence_signs": list(edge.incidence_signs),
                } for edge in self.signed_faces
            ],
            "pd_export": [
                {"crossing_id": entry.crossing_id,
                 "arcs": list(entry.arcs),
                 "crossing_kind": entry.crossing_kind}
                for entry in self.pd_code
            ],
        }


def _component_id(term_index: int) -> str:
    return f"strand-{term_index:02d}"


def _expanded_entries(term: RankOneTerm) -> dict[tuple[int, int, int], Fraction]:
    supports: list[tuple[tuple[int, Fraction], ...]] = []
    for factor in term.factors:
        support = tuple((index, value) for index, value in enumerate(factor)
                        if value != 0)
        require(bool(support), "trusted source contains a zero factor")
        supports.append(support)
    entries: dict[tuple[int, int, int], Fraction] = {}
    for selected in product(*supports):
        coordinate = tuple(index for index, _ in selected)
        coefficient = Fraction(1)
        for _, value in selected:
            coefficient *= value
        require(coefficient != 0, "expanded support contains a zero coefficient")
        entries[coordinate] = coefficient  # type: ignore[index]
    return entries


def _pairwise_cancellations(
    source: Decomposition,
) -> tuple[tuple[tuple[int, int, int], int, Fraction, int, Fraction], ...]:
    incidences: dict[tuple[int, int, int], list[tuple[int, Fraction]]] = {}
    for term_index, term in enumerate(source.terms):
        for coordinate, coefficient in _expanded_entries(term).items():
            incidences.setdefault(coordinate, []).append((term_index, coefficient))

    witnesses: list[tuple[tuple[int, int, int], int, Fraction, int, Fraction]] = []
    for coordinate in sorted(incidences):
        positive: dict[Fraction, list[int]] = {}
        negative: dict[Fraction, list[int]] = {}
        for term_index, coefficient in incidences[coordinate]:
            bucket = positive if coefficient > 0 else negative
            bucket.setdefault(abs(coefficient), []).append(term_index)
        for magnitude in sorted(set(positive) & set(negative)):
            positive_slots = sorted(positive[magnitude])
            negative_slots = sorted(negative[magnitude])
            for positive_slot, negative_slot in zip(positive_slots, negative_slots):
                endpoints = sorted(((positive_slot, magnitude),
                                    (negative_slot, -magnitude)))
                witnesses.append((coordinate, endpoints[0][0], endpoints[0][1],
                                  endpoints[1][0], endpoints[1][1]))
    witnesses.sort(key=lambda item: (item[0], item[1], item[3]))
    require(len(witnesses) <= MAX_SHARED_FACE_INCIDENCES,
            "shared-face incidence count exceeds its hard ceiling")
    return tuple(witnesses)


def _build_diagram(source: Decomposition) -> WiringDiagram:
    component_ids = tuple(_component_id(index) for index in range(len(source.terms)))
    component_occurrences: dict[str, list[str]] = {
        component_id: [] for component_id in component_ids
    }
    incident_records: dict[str, list[tuple[tuple[int, int, int], str, str]]] = {
        component_id: [] for component_id in component_ids
    }
    edges: list[SignedSharedFace] = []
    for position, (coordinate, left_term, left_coefficient,
                   right_term, right_coefficient) in enumerate(
                       _pairwise_cancellations(source)):
        edge_id = f"face-{position:06d}"
        left = _component_id(left_term)
        right = _component_id(right_term)
        coefficients = (
            RationalCoefficient.from_fraction(left_coefficient),
            RationalCoefficient.from_fraction(right_coefficient),
        )
        sheets = (1 if left_coefficient > 0 else -1,
                  1 if right_coefficient > 0 else -1)
        edges.append(SignedSharedFace(
            edge_id=edge_id,
            endpoints=(left, right),
            tensor_coordinate=coordinate,
            coefficient_witnesses=coefficients,
            cover_sheets=sheets,
            incidence_signs=sheets,
        ))
        component_occurrences[left].append(edge_id)
        component_occurrences[right].append(edge_id)
        incident_records[left].append((coordinate, right, edge_id))
        incident_records[right].append((coordinate, left, edge_id))

    for component_id in component_ids:
        component_occurrences[component_id] = [
            record[2] for record in sorted(incident_records[component_id])
        ]

    arc_labels: dict[str, tuple[int, ...]] = {}
    next_arc = 0
    for component_id in component_ids:
        degree = len(component_occurrences[component_id])
        labels = tuple(range(next_arc, next_arc + degree))
        next_arc += degree
        arc_labels[component_id] = labels

    port_lookup: dict[tuple[str, str], tuple[int, int]] = {}
    for component_id in component_ids:
        occurrences = component_occurrences[component_id]
        labels = arc_labels[component_id]
        for index, crossing_id in enumerate(occurrences):
            port_lookup[(crossing_id, component_id)] = (
                labels[index - 1], labels[index])

    crossings: list[FourValentCrossing] = []
    pd_code: list[PDEntry] = []
    for edge in edges:
        left, right = edge.endpoints
        ports = port_lookup[(edge.edge_id, left)] + port_lookup[(edge.edge_id, right)]
        crossings.append(FourValentCrossing(
            edge.edge_id, (left, right), ports, "virtual", "none",
            VIRTUAL_SEMANTICS,
        ))
        pd_code.append(PDEntry(edge.edge_id, ports, "V"))

    strands = tuple(
        StrandComponent(component_id, term_index,
                        tuple(component_occurrences[component_id]),
                        arc_labels[component_id])
        for term_index, component_id in enumerate(component_ids)
    )
    vertices = tuple(
        FatgraphVertex(component_id,
                       tuple(component_occurrences[component_id]))
        for component_id in component_ids
    )
    return WiringDiagram(
        DIAGRAM_SCHEMA,
        presentation_sha256(source),
        VIRTUAL_SEMANTICS,
        strands,
        tuple(crossings),
        vertices,
        tuple(edges),
        tuple(pd_code),
    )


@_normalize_public_error
def construct_wiring_diagram(source: object) -> WiringDiagram:
    decomposition = _admit_source_impl(source)
    diagram = _build_diagram(decomposition)
    _verify_wiring_diagram_shape_impl(diagram)
    require(diagram == _build_diagram(decomposition),
            "constructor failed its semantic reconstruction")
    return diagram


def _coefficient_fraction(value: object, label: str) -> Fraction:
    require(type(value) is RationalCoefficient,
            f"{label} must use exact RationalCoefficient storage")
    numerator = value.numerator
    denominator = value.denominator
    require(type(numerator) is int and type(denominator) is int
            and denominator > 0 and gcd(abs(numerator), denominator) == 1
            and abs(numerator).bit_length() <= MAX_EXPANDED_COEFFICIENT_BITS
            and denominator.bit_length() <= MAX_EXPANDED_COEFFICIENT_BITS,
            f"{label} is not a normalized bounded rational witness")
    return Fraction(numerator, denominator)


def _verify_wiring_diagram_shape_impl(diagram: object) -> None:
    require(type(diagram) is WiringDiagram, "diagram must use exact V1 storage")
    value = diagram
    require(type(value.schema) is str and value.schema == DIAGRAM_SCHEMA
            and type(value.source_sha256) is str
            and SHA256_RE.fullmatch(value.source_sha256) is not None
            and type(value.crossing_semantics) is str
            and value.crossing_semantics == VIRTUAL_SEMANTICS,
            "diagram header, digest, or semantics is malformed")
    collections = (
        value.strands, value.crossings, value.vertices,
        value.signed_faces, value.pd_code,
    )
    require(all(type(values) is tuple for values in collections),
            "diagram collections must use exact tuple storage")
    require(1 <= len(value.strands) <= MAX_DIAGRAM_TERMS
            and len(value.vertices) == len(value.strands)
            and len(value.crossings) == len(value.signed_faces) == len(value.pd_code)
            <= MAX_SHARED_FACE_INCIDENCES,
            "strand/crossing/face/PD cardinalities are invalid")
    typed_collections = (
        (value.strands, StrandComponent),
        (value.crossings, FourValentCrossing),
        (value.vertices, FatgraphVertex),
        (value.signed_faces, SignedSharedFace),
        (value.pd_code, PDEntry),
    )
    require(all(all(type(item) is kind for item in values)
                for values, kind in typed_collections),
            "diagram collections must contain exact typed records")

    component_ids: list[str] = []
    for position, strand in enumerate(value.strands):
        _strict_text(strand.component_id, f"strand {position} component ID")
        require(type(strand.term_index) is int
                and strand.term_index == position
                and strand.component_id == _component_id(position)
                and type(strand.crossing_order) is tuple
                and len(strand.crossing_order) <= len(value.crossings)
                and type(strand.arc_labels) is tuple
                and len(strand.arc_labels) == len(strand.crossing_order),
                "strand component storage exceeds the bounded face domain")
        require(all(type(edge_id) is str for edge_id in strand.crossing_order)
                and len(strand.crossing_order) == len(set(strand.crossing_order)),
                "strand component is not the canonical bounded Brent-slot strand")
        component_ids.append(strand.component_id)
    require(len(component_ids) == len(set(component_ids)),
            "strand component IDs repeat")
    component_set = set(component_ids)

    vertex_ids: list[str] = []
    for position, vertex in enumerate(value.vertices):
        _strict_text(vertex.vertex_id, f"vertex {position} ID")
        require(type(vertex.cyclic_order) is tuple
                and len(vertex.cyclic_order) <= len(value.crossings),
                "rotation-system vertex exceeds the bounded face domain")
        require(all(type(edge_id) is str for edge_id in vertex.cyclic_order)
                and len(vertex.cyclic_order) == len(set(vertex.cyclic_order)),
                "rotation-system vertex has malformed cyclic storage")
        vertex_ids.append(vertex.vertex_id)
    require(len(vertex_ids) == len(component_ids)
            and len(vertex_ids) == len(set(vertex_ids))
            and set(vertex_ids) == component_set,
            "vertex IDs must biject the complete strand-component domain")

    edge_ids: list[str] = []
    endpoint_occurrences: dict[str, list[str]] = {
        component_id: [] for component_id in component_ids
    }
    face_by_id: dict[str, SignedSharedFace] = {}
    for position, edge in enumerate(value.signed_faces):
        _strict_text(edge.edge_id, f"face {position} edge ID")
        require(edge.edge_id == f"face-{position:06d}"
                and type(edge.endpoints) is tuple and len(edge.endpoints) == 2,
                "shared face has a noncanonical ID or endpoint-pair shape")
        left, right = edge.endpoints
        require(type(left) is str and type(right) is str
                and left in component_set and right in component_set
                and left != right
                and component_ids.index(left) < component_ids.index(right),
                "shared face endpoints are invalid or unordered")
        coordinate = edge.tensor_coordinate
        require(type(coordinate) is tuple and len(coordinate) == 3,
                "shared face must name one exact expanded tensor coordinate")
        require(all(type(index) is int and 0 <= index < dimension
                    for index, dimension in zip(coordinate, CHART_DIMENSIONS)),
                "shared-face tensor coordinate is outside the <2,2,2> chart")
        require(type(edge.coefficient_witnesses) is tuple
                and len(edge.coefficient_witnesses) == 2,
                "shared face must carry exactly two coefficient witnesses")
        left_coefficient = _coefficient_fraction(
            edge.coefficient_witnesses[0], "left coefficient witness")
        right_coefficient = _coefficient_fraction(
            edge.coefficient_witnesses[1], "right coefficient witness")
        require(left_coefficient != 0 and right_coefficient != 0
                and left_coefficient + right_coefficient == 0,
                "shared face is not an exact pairwise source-ring cancellation")
        expected_sheets = (
            1 if left_coefficient > 0 else -1,
            1 if right_coefficient > 0 else -1,
        )
        require(type(edge.cover_sheets) is tuple and len(edge.cover_sheets) == 2
                and all(type(sheet) is int and sheet in (-1, 1)
                        for sheet in edge.cover_sheets)
                and edge.cover_sheets == expected_sheets
                and type(edge.incidence_signs) is tuple
                and len(edge.incidence_signs) == 2
                and all(type(sign) is int and sign in (-1, 1)
                        for sign in edge.incidence_signs)
                and edge.incidence_signs == expected_sheets,
                "orientation sheets/signs do not derive from cancelling coefficients")
        edge_ids.append(edge.edge_id)
        face_by_id[edge.edge_id] = edge
        endpoint_occurrences[left].append(edge.edge_id)
        endpoint_occurrences[right].append(edge.edge_id)
    require(len(edge_ids) == len(set(edge_ids)), "shared-face edge IDs repeat")
    edge_set = set(edge_ids)

    arc_owner: dict[int, str] = {}
    strand_by_id = {strand.component_id: strand for strand in value.strands}
    next_expected_arc = 0
    for strand in value.strands:
        require(set(strand.crossing_order) == set(endpoint_occurrences[strand.component_id])
                and len(strand.crossing_order) ==
                    len(endpoint_occurrences[strand.component_id]),
                "strand crossing order misses or duplicates an incident face")
        expected_rotation = tuple(sorted(
            strand.crossing_order,
            key=lambda edge_id: (
                face_by_id[edge_id].tensor_coordinate,
                face_by_id[edge_id].endpoints[1]
                if face_by_id[edge_id].endpoints[0] == strand.component_id
                else face_by_id[edge_id].endpoints[0],
                edge_id,
            ),
        ))
        require(strand.crossing_order == expected_rotation,
                "strand crossing order differs from the canonical rotation")
        expected_arc_labels = tuple(range(
            next_expected_arc,
            next_expected_arc + len(strand.crossing_order)))
        require(strand.arc_labels == expected_arc_labels,
                "strand arc labels differ from the canonical contiguous domain")
        next_expected_arc += len(strand.crossing_order)
        for label in strand.arc_labels:
            require(type(label) is int and label >= 0 and label not in arc_owner,
                    "PD arc label has a non-exact type or multiple owners")
            arc_owner[label] = strand.component_id

    vertex_by_id = {vertex.vertex_id: vertex for vertex in value.vertices}
    require(tuple(vertex_by_id) == tuple(component_ids),
            "rotation-system vertex order differs from the strand domain")
    for component_id in component_ids:
        require(vertex_by_id[component_id].cyclic_order ==
                strand_by_id[component_id].crossing_order,
                "rotation-system cyclic order differs from its slot strand")

    crossing_ids: list[str] = []
    pd_ids: list[str] = []
    arc_uses: dict[int, int] = {label: 0 for label in arc_owner}
    for position, (crossing, entry) in enumerate(zip(value.crossings, value.pd_code)):
        _strict_text(crossing.crossing_id, f"crossing {position} ID")
        require(type(crossing.component_pair) is tuple
                and len(crossing.component_pair) == 2
                and all(type(component_id) is str
                        for component_id in crossing.component_pair),
                "crossing component pair must have exactly two entries")
        require(type(crossing.ports) is tuple and len(crossing.ports) == 4
                and all(type(port) is int for port in crossing.ports),
                "crossing ports must have exactly four entries")
        require(type(entry.crossing_id) is str
                and type(entry.arcs) is tuple and len(entry.arcs) == 4
                and all(type(arc) is int for arc in entry.arcs)
                and type(entry.crossing_kind) is str,
                "PD entry has malformed exact tuple storage")
        face = value.signed_faces[position]
        require(crossing.crossing_id == face.edge_id
                and crossing.component_pair == face.endpoints
                and all(type(port) is int and port in arc_owner
                        for port in crossing.ports)
                and type(crossing.crossing_kind) is str
                and crossing.crossing_kind == "virtual"
                and type(crossing.over_under) is str
                and crossing.over_under == "none"
                and type(crossing.virtual_semantics) is str
                and crossing.virtual_semantics == VIRTUAL_SEMANTICS
                and entry.crossing_id == face.edge_id
                and entry.arcs == crossing.ports
                and entry.crossing_kind == "V",
                "crossing is not exact four-valent virtual PD data")
        require(all(arc_owner[port] == crossing.component_pair[index // 2]
                    for index, port in enumerate(crossing.ports)),
                "crossing ports are attached to the wrong strand")
        for port in crossing.ports:
            arc_uses[port] += 1
        crossing_ids.append(crossing.crossing_id)
        pd_ids.append(entry.crossing_id)
    require(tuple(crossing_ids) == tuple(edge_ids)
            and tuple(pd_ids) == tuple(edge_ids),
            "crossings and PD export are not aligned with signed faces")
    require(all(count == 2 for count in arc_uses.values()),
            "each closed PD arc must occur exactly twice")


@_normalize_public_error
def verify_wiring_diagram_shape(diagram: object) -> None:
    _verify_wiring_diagram_shape_impl(diagram)


@_normalize_public_error
def verify_wiring_diagram(source: object, diagram: object) -> None:
    decomposition = _admit_source_impl(source)
    _verify_wiring_diagram_shape_impl(diagram)
    require(type(diagram) is WiringDiagram
            and diagram.source_sha256 == presentation_sha256(decomposition),
            "diagram is bound to a different source presentation")
    require(diagram == _build_diagram(decomposition),
            "diagram differs from deterministic V1 reconstruction")


def compare_rebuilt_diagrams(left_source: object, right_source: object,
                             *, expected_relation: object) -> dict[str, object]:
    """Infrastructure-only structural comparison; this proves no move theorem."""
    require(type(expected_relation) is str and expected_relation in {
        record["expected_relation"] for record in expected_move_table()
    }, "diagram comparison requires a registered expected relation")
    left = construct_wiring_diagram(left_source)
    right = construct_wiring_diagram(right_source)
    return {
        "expected_relation": expected_relation,
        "source_equal": left.source_sha256 == right.source_sha256,
        "strand_count_delta": len(right.strands) - len(left.strands),
        "crossing_count_delta": len(right.crossings) - len(left.crossings),
        "pd_entry_count_delta": len(right.pd_code) - len(left.pd_code),
        "fixture_only": True,
        "research_correspondence_attempt_executed": False,
    }


def expected_move_table() -> tuple[dict[str, object], ...]:
    relations = {
        "presentation_gauge": "typed_PD_relabeling_candidate",
        "parallel_permutation": "strand_component_permutation_candidate",
        "parallel_associativity": "fatgraph_parenthesization_forgetful_candidate",
        "Kronecker_left_distribution": "left_virtual_tangle_distribution_candidate",
        "Kronecker_right_distribution": "right_virtual_tangle_distribution_candidate",
        "Kronecker_left_collect": "left_virtual_tangle_collection_candidate",
        "Kronecker_right_collect": "right_virtual_tangle_collection_candidate",
        "hub_expand": "orientation_double_cover_hub_expansion_candidate",
        "hub_collapse": "orientation_double_cover_hub_collapse_candidate",
        "reversible_syzygy": "presentation_relative_virtual_move_candidate",
    }
    require(tuple(relations) == IMPLEMENTED_REWRITE_KINDS,
            "expected move table lost or reordered an implemented generator")
    return tuple({
        "rewrite_kind": kind,
        "expected_relation": relation,
        "activation_prerequisite": "RR-P5-DIAGRAM-CONSTRUCTION/V1=THM",
        "attempt_instantiated": False,
        "executed_fixture_count": 0,
        "attempt_terminal": None,
    } for kind, relation in relations.items())


def deterministic_fixtures() -> tuple[Decomposition, ...]:
    return (naive_decomposition(CHART_FORMAT, Q), strassen_decomposition(Q))


def randomized_in_schema_fixtures(
    count: int = RANDOM_FIXTURE_COUNT,
) -> tuple[Decomposition, ...]:
    _strict_int(count, "random fixture count", lower=1, upper=64)
    random = Random(RANDOM_FIXTURE_SEED)
    space = CHART_FORMAT.tensor_space(Q)
    fixtures: list[Decomposition] = []
    for fixture_index in range(count):
        terms: list[RankOneTerm] = []
        for _ in range(1 + fixture_index % 7):
            factors = []
            for dimension in space.dimensions:
                values = tuple(random.choice((-1, 0, 1)) for _ in range(dimension))
                if not any(values):
                    position = random.randrange(dimension)
                    values = tuple(1 if index == position else 0
                                   for index in range(dimension))
                factors.append(values)
            terms.append(RankOneTerm(space, tuple(factors)))
        fixtures.append(Decomposition(space, tuple(terms)))
    return tuple(fixtures)


def _production_presentations(count: int) -> tuple[Decomposition, ...]:
    _strict_int(count, "production prefix count", lower=1,
                upper=PRODUCTION_PRESENTATION_CAP + 1)
    source = strassen_decomposition(Q)
    values = []
    for index in range(count):
        width = 1 + index % len(source.terms)
        rotation = (index // len(source.terms)) % len(source.terms)
        scale = 1 + index // (len(source.terms) ** 2)
        terms = [source.terms[(rotation + offset) % len(source.terms)]
                 for offset in range(width)]
        terms[0] = terms[0].scale_factor(0, scale)
        values.append(Decomposition(source.space, terms))
    result = tuple(values)
    require(len({presentation_sha256(value) for value in result}) == len(result),
            "declared production enumeration repeated a presentation")
    return result


def constructor_attempt() -> tuple[dict[str, object], dict[str, object]]:
    # Preflight witnesses the 129th presentation before any production build.
    preflight = _production_presentations(PRODUCTION_PRESENTATION_CAP + 1)
    admitted = preflight[:PRODUCTION_PRESENTATION_CAP]
    require(len(preflight) == 129 and len(admitted) == 128,
            "constructor cap preflight did not expose exactly witness 129")
    digests: list[str] = []
    component_totals = {branch: 0 for branch in CONSTRUCTOR_BRANCHES}
    for source in admitted:
        diagram = construct_wiring_diagram(source)
        # This source-bound semantic verification is a production admission gate.
        verify_wiring_diagram(source, diagram)
        digests.append(diagram.source_sha256)
        component_totals["STRANDS"] += len(diagram.strands)
        component_totals["FOUR-VALENT-CROSSINGS"] += len(diagram.crossings)
        component_totals["ROTATION-SYSTEM"] += len(diagram.vertices)
        component_totals["SIGN-DATA"] += len(diagram.signed_faces)
        component_totals["PD-EXPORT"] += len(diagram.pd_code)
    prefix_digest = sha256("".join(digests).encode("ascii")).hexdigest()
    implementation_sha256 = sha256(Path(__file__).read_bytes()).hexdigest()
    unexplored = [
        "DECLARED-ENUMERATION-ORDINALS-GE-128",
        "ALL-OTHER-EXACT-Q-IN-SCHEMA-PRESENTATIONS",
        "EXACT-Q-SCALARS-ABOVE-256-BIT-NUMERATOR-OR-DENOMINATOR-ADMISSION",
        "EXACT-Q-PRESENTATIONS-WITH-MORE-THAN-64-BRENT-SLOTS",
        "EXACT-Q-PRESENTATIONS-OUTSIDE-THE-NONZERO-TERM-LOCUS",
    ]
    ledger_entries = [{
        "row_id": "RR-P5-DIAGRAM-CONSTRUCTION/V1",
        "universe_id": "RR-P5-DIAGRAM-CONSTRUCTION/V1-UNIVERSE",
        "branch_id": branch,
        "disposition": "capped-inconclusive",
        "cap": CONSTRUCTOR_CAP_CONTRACT,
        "evidence": [{
            "path": "wiring_diagram.py",
            "sha256": implementation_sha256,
        }],
        "unexplored": list(unexplored),
    } for branch in CONSTRUCTOR_BRANCHES]
    coverage = {
        "schema_version": 1,
        "certificate_type": "constructor_coverage_ledger",
        "fixture_only": False,
        "row_id": "RR-P5-DIAGRAM-CONSTRUCTION/V1",
        "terminal": "EXP_INCONCLUSIVE",
        "ledger_schema": COVERAGE_SCHEMA,
        "universe_id": "RR-P5-DIAGRAM-CONSTRUCTION/V1-UNIVERSE",
        "declared_cap": CONSTRUCTOR_CAP_CONTRACT,
        "branches": ledger_entries,
        "complete": True,
    }
    naive, strassen = deterministic_fixtures()
    naive_diagram = construct_wiring_diagram(naive)
    strassen_diagram = construct_wiring_diagram(strassen)
    require((len(naive_diagram.strands), len(naive_diagram.signed_faces)) == (8, 0)
            and (len(strassen_diagram.strands),
                 len(strassen_diagram.signed_faces)) == (7, 12),
            "named Q-chart cancellation regression changed")
    report = {
        "family": DIAGRAM_FAMILY,
        "schema": "P5-DIAGRAM-CONSTRUCTOR-REPORT-V1",
        "row_id": "RR-P5-DIAGRAM-CONSTRUCTION/V1",
        "terminal": "EXP_INCONCLUSIVE",
        "constructor_fixture_only": False,
        "coverage_complete": True,
        "coverage_sha256": sha256(canonical_json_bytes(coverage)).hexdigest(),
        "chart": "<2,2,2>",
        "base_ring_locus": "Q",
        "scalar_admission": {
            "exact_types": ["int", "Fraction"],
            "numerator_bit_cap": MAX_SCALAR_BITS,
            "denominator_bit_cap": MAX_SCALAR_BITS,
            "derived_expanded_coefficient_bit_cap":
                MAX_EXPANDED_COEFFICIENT_BITS,
            "over_bound_disposition": "unexplored constructor frontier",
        },
        "crossing_semantics": {
            "kind": "virtual",
            "over_under": "none",
            "definition": VIRTUAL_SEMANTICS,
            "pairing_convention": PAIRING_CONVENTION,
            "collective_unequal_cancellations": "outside V1 pairwise semantics",
        },
        "orientation_double_cover_convention": (
            "The endpoint carrying a positive exact expanded-cell coefficient "
            "lies on sheet +1 and the negative endpoint on sheet -1; incidence "
            "signs equal those coefficient-derived sheets."
        ),
        "named_regressions": {
            "naive_Q": {"slot_vertices": 8, "strands": 8,
                        "shared_faces": 0, "virtual_crossings": 0},
            "strassen_Q": {"slot_vertices": 7, "strands": 7,
                           "shared_faces": 12, "virtual_crossings": 12},
        },
        "audited_production_presentations": len(admitted),
        "production_preflight": {
            "performed_before_construction": True,
            "requested_witness_count": 129,
            "presentation_cap": 128,
            "admitted_full_domain": False,
            "audited_prefix_sha256": prefix_digest,
            "unexplored_frontier": unexplored,
            "enumeration": (
                "ordinal i selects width=1+i mod 7, rotation=floor(i/7) mod "
                "7, and positive rational first-factor scale=1+floor(i/49) "
                "from the ordered Strassen source"
            ),
        },
        "audited_component_totals": component_totals,
        "conditional_correspondence": {
            "row_id": "RR-P5-MOVE-CORRESPONDENCE/V1",
            "activation_prerequisite": "constructor V1 THM",
            "attempt_instantiated": False,
            "attempt_executed": False,
            "attempt_terminal": None,
            "deferral": None,
        },
        "expected_move_table": list(expected_move_table()),
        "nonclaims": [
            "no presentation-independent knot or link class",
            "no Reidemeister completeness",
            "no collective unequal-cancellation crossing semantics",
            "no move-correspondence attempt or terminal",
            "no framework retirement",
        ],
    }
    return report, coverage


def engineering_fixture_report() -> dict[str, object]:
    fixtures = deterministic_fixtures() + randomized_in_schema_fixtures()
    crossings = 0
    for source in fixtures:
        first = construct_wiring_diagram(source)
        second = construct_wiring_diagram(source)
        require(first == second, "diagram reconstruction is nondeterministic")
        verify_wiring_diagram(source, first)
        crossings += len(first.crossings)
    naive, strassen = deterministic_fixtures()
    return {
        "fixture_only": True,
        "deterministic_fixture_count": 2,
        "random_seed": RANDOM_FIXTURE_SEED,
        "randomized_in_schema_fixture_count": RANDOM_FIXTURE_COUNT,
        "rebuild_compare_count": len(fixtures),
        "total_virtual_crossings": crossings,
        "named_Q_counts": {
            "naive": len(construct_wiring_diagram(naive).crossings),
            "strassen": len(construct_wiring_diagram(strassen).crossings),
        },
        "implemented_generator_rows": len(expected_move_table()),
        "correspondence_attempt_instantiated": False,
        "correspondence_generator_executions": 0,
    }


def main() -> None:
    report, coverage = constructor_attempt()
    fixtures = engineering_fixture_report()
    require(report["terminal"] == "EXP_INCONCLUSIVE"
            and coverage["fixture_only"] is False
            and fixtures["named_Q_counts"] == {"naive": 0, "strassen": 12}
            and fixtures["correspondence_generator_executions"] == 0,
            "constructor terminal, named counts, or correspondence activation regressed")
    print("Plan-5 diagram constructor: EXP_INCONCLUSIVE")
    print("naive Q: 0; Strassen Q: 12 cancelling virtual crossings [ok]")
    print("typed strands/crossings/rotation/sign/PD fixtures: PASS")
    print("move correspondence attempt: NOT INSTANTIATED")


if __name__ == "__main__":
    main()
