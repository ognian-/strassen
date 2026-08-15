#!/usr/bin/env python3
"""Strict records for Plan 23's seven-arm ``A+`` entrance atlas.

The records keep three levels deliberately separate: a literal missing
factor witness, an exact relative equality between two entrance arms, and a
later target-incident atom-search row.  Digests index those objects; equality
is always checked from literal factors and sparse tensor entries first.
"""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass, field
from typing import Mapping, Sequence

from plan17_records import TermWitness, term_sum
from plan22_records import SourceOwnerBinding, full_witness_class_id
from u3_branch import stable_digest


PLAN23_SCHEMA_VERSION = 1
Corner = tuple[tuple[int, int], tuple[int, int], tuple[int, int]]


class Plan23RecordError(ValueError):
    """A cut, relative relation, target shell, or cursor is malformed."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise Plan23RecordError(message)


def valid_id(value: object) -> bool:
    return (
        type(value) is str and len(value) == 64
        and all(character in "0123456789abcdef" for character in value)
    )


def _canonical_witnesses(
    values: Sequence[TermWitness], *, allow_empty: bool = False,
    allow_repeated: bool = False,
) -> tuple[TermWitness, ...]:
    rows = tuple(values)
    expected = tuple(sorted(rows, key=lambda row: (
        row.term_key, full_witness_class_id(row), row.term_sha256,
    )))
    _require(
        (allow_empty or bool(rows)) and rows == expected
        and all(type(row) is TermWitness for row in rows)
        and (
            allow_repeated
            or len({full_witness_class_id(row) for row in rows}) == len(rows)
        ),
        "full-witness side is empty, duplicated, or noncanonical",
    )
    return rows


def _canonical_corners(values: Sequence[Corner]) -> tuple[Corner, ...]:
    rows = tuple(values)
    _require(
        rows == tuple(sorted(set(rows))) and rows
        and all(
            type(corner) is tuple and len(corner) == 3
            and all(
                type(pair) is tuple and len(pair) == 2
                and pair == tuple(sorted(set(pair)))
                and all(type(value) is int and 0 <= value < 3
                        for value in pair)
                for pair in corner
            )
            for corner in rows
        ),
        "supporting-corner family is empty or malformed",
    )
    return rows


def _witness_data(values: Sequence[TermWitness]) -> list[dict[str, object]]:
    return [row.to_data() for row in values]


@dataclass(frozen=True, slots=True)
class CutGeometry:
    """Literal dictionary/corner geometry of one demanded full witness."""

    witness: TermWitness
    factor_support_masks: tuple[int, int, int]
    expanded_cells: tuple[int, ...]
    profile: str
    spatial_class: str
    goal_bucket: int
    goal_pins: tuple[int, ...]
    curvature: int
    inside_corner_cells: tuple[int, ...]
    outside_corner_cells: tuple[int, ...]
    old_v_hits: tuple[int, ...]
    repair_port_collision: bool
    supporting_corners: tuple[Corner, ...]
    overlap_words: tuple[str, ...]
    geometry_id: str

    def __post_init__(self) -> None:
        cells = tuple(sorted(set(self.expanded_cells)))
        inside = tuple(sorted(set(self.inside_corner_cells)))
        outside = tuple(sorted(set(self.outside_corner_cells)))
        old_v = tuple(sorted(set(self.old_v_hits)))
        _canonical_corners(self.supporting_corners)
        payload = self._payload()
        _require(
            type(self.witness) is TermWitness
            and self.factor_support_masks == self.witness.support_masks
            and self.profile == self.witness.profile
            and self.spatial_class == self.witness.spatial_class
            and cells == self.expanded_cells
            and cells == tuple(cell for cell, _ in self.witness.entries)
            and inside == self.inside_corner_cells
            and outside == self.outside_corner_cells
            and set(inside).isdisjoint(outside)
            and tuple(sorted(inside + outside)) == cells
            and old_v == self.old_v_hits and set(old_v) <= set(cells)
            and type(self.goal_bucket) is int and 0 <= self.goal_bucket <= 2
            and self.goal_pins == tuple(sorted(set(self.goal_pins)))
            and len(self.goal_pins) == self.goal_bucket
            and type(self.curvature) is int and self.curvature >= 0
            and type(self.repair_port_collision) is bool
            and self.overlap_words == tuple(
                "".join(str(len(set(pair) & {0, 1})) for pair in corner)
                for corner in self.supporting_corners
            )
            and all(len(word) == 3 and set(word) <= {"1", "2"}
                    for word in self.overlap_words)
            and valid_id(self.geometry_id)
            and self.geometry_id == stable_digest(payload),
            "cut geometry is inconsistent with its literal witness",
        )

    @classmethod
    def create(cls, **values: object) -> "CutGeometry":
        row = object.__new__(cls)
        for name in (
            "witness", "factor_support_masks", "expanded_cells", "profile",
            "spatial_class", "goal_bucket", "goal_pins", "curvature",
            "inside_corner_cells", "outside_corner_cells", "old_v_hits",
            "repair_port_collision", "supporting_corners", "overlap_words",
        ):
            object.__setattr__(row, name, values[name])
        object.__setattr__(row, "geometry_id", stable_digest(row._payload()))
        row.__post_init__()
        return row

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan23_cut_geometry_v1",
            "witness": self.witness.to_data(),
            "witness_class_id": full_witness_class_id(self.witness),
            "factor_support_masks": list(self.factor_support_masks),
            "expanded_cells": list(self.expanded_cells),
            "profile": self.profile,
            "spatial_class": self.spatial_class,
            "goal_bucket": self.goal_bucket,
            "goal_pins": list(self.goal_pins),
            "curvature": self.curvature,
            "inside_corner_cells": list(self.inside_corner_cells),
            "outside_corner_cells": list(self.outside_corner_cells),
            "old_v_hits": list(self.old_v_hits),
            "repair_port_collision": self.repair_port_collision,
            "supporting_corners": [
                [list(pair) for pair in corner]
                for corner in self.supporting_corners
            ],
            "overlap_words": list(self.overlap_words),
        }

    def to_data(self) -> dict[str, object]:
        return {**self._payload(), "geometry_id": self.geometry_id}


@dataclass(frozen=True, slots=True)
class CutAncestry:
    """Exact source-relative producer hyperedges for one missing witness.

    This is an AND-hypergraph summary, not ordinary graph reachability.  Each
    minimum gap set retains every simultaneously required outside-source
    witness class.
    """

    target_witness: TermWitness
    producer_operation_ids: tuple[str, ...]
    consumer_operation_ids: tuple[str, ...]
    source_ready_producer_ids: tuple[str, ...]
    minimum_missing_count: int | None
    minimum_gap_sets: tuple[tuple[str, ...], ...]
    downstream_dependent_producer_ids: tuple[str, ...]
    provenance_ancestry_ids: tuple[str, ...]
    ancestry_id: str

    def __post_init__(self) -> None:
        producers = tuple(sorted(set(self.producer_operation_ids)))
        consumers = tuple(sorted(set(self.consumer_operation_ids)))
        source_ready = tuple(sorted(set(self.source_ready_producer_ids)))
        gaps = tuple(sorted(set(tuple(sorted(set(row)))
                                for row in self.minimum_gap_sets)))
        _require(
            type(self.target_witness) is TermWitness
            and self.producer_operation_ids == producers
            and self.consumer_operation_ids == consumers and consumers
            and all(valid_id(row) for row in producers + consumers)
            and self.source_ready_producer_ids == source_ready
            and set(source_ready) <= set(producers)
            and ((self.minimum_missing_count is None
                  and not producers and not gaps)
                 or (type(self.minimum_missing_count) is int
                     and self.minimum_missing_count >= 0
                     and bool(producers) and self.minimum_gap_sets == gaps
                     and gaps
                     and all(len(row) == self.minimum_missing_count
                             for row in gaps)))
            and self.downstream_dependent_producer_ids
            == tuple(sorted(set(self.downstream_dependent_producer_ids)))
            and set(self.downstream_dependent_producer_ids) <= set(producers)
            and self.provenance_ancestry_ids
            == tuple(sorted(set(self.provenance_ancestry_ids)))
            and valid_id(self.ancestry_id)
            and self.ancestry_id == stable_digest(self._payload()),
            "cut ancestry lost its exact AND-prerequisite gaps",
        )

    @classmethod
    def create(cls, **values: object) -> "CutAncestry":
        row = object.__new__(cls)
        for name in (
            "target_witness", "producer_operation_ids",
            "consumer_operation_ids", "source_ready_producer_ids",
            "minimum_missing_count", "minimum_gap_sets",
            "downstream_dependent_producer_ids", "provenance_ancestry_ids",
        ):
            object.__setattr__(row, name, values[name])
        object.__setattr__(row, "ancestry_id", stable_digest(row._payload()))
        row.__post_init__()
        return row

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan23_cut_ancestry_v1",
            "target_witness": self.target_witness.to_data(),
            "target_witness_class_id": full_witness_class_id(
                self.target_witness
            ),
            "producer_operation_ids": list(self.producer_operation_ids),
            "consumer_operation_ids": list(self.consumer_operation_ids),
            "source_ready_producer_ids": list(
                self.source_ready_producer_ids
            ),
            "minimum_missing_count": self.minimum_missing_count,
            "minimum_gap_sets": [list(row) for row in self.minimum_gap_sets],
            "downstream_dependent_producer_ids": list(
                self.downstream_dependent_producer_ids
            ),
            "provenance_ancestry_ids": list(self.provenance_ancestry_ids),
        }

    def to_data(self) -> dict[str, object]:
        return {**self._payload(), "ancestry_id": self.ancestry_id}


@dataclass(frozen=True, slots=True)
class AEntranceCut:
    """One raw source-relative arm ``C_i + w_i -> A+``."""

    operation_id: str
    tier: str
    a_plus_witness: TermWitness
    required_terms: tuple[TermWitness, ...]
    produced_terms: tuple[TermWitness, ...]
    source_present: tuple[SourceOwnerBinding, ...]
    missing_witness: TermWitness
    geometry: CutGeometry
    ancestry: CutAncestry
    provenance_ids: tuple[str, ...]
    inverse_operation_ids: tuple[str, ...]
    exact_fixed_reachable: bool
    termkey_fixed_but_full_witness_missing: bool
    continuation_pairs: tuple[tuple[str, str], ...]
    registry_object: object = field(compare=False, repr=False)
    cut_id: str = ""

    def __post_init__(self) -> None:
        required = _canonical_witnesses(self.required_terms)
        produced = _canonical_witnesses(self.produced_terms)
        source_classes = {
            full_witness_class_id(row.witness) for row in self.source_present
        }
        missing_class = full_witness_class_id(self.missing_witness)
        a_class = full_witness_class_id(self.a_plus_witness)
        a_outputs = tuple(
            row for row in self.produced_terms
            if full_witness_class_id(row) == a_class
        )
        _require(
            valid_id(self.operation_id) and self.tier in {"Z1", "Z2-learned"}
            and self.required_terms == required
            and self.produced_terms == produced
            and a_outputs == (self.a_plus_witness,)
            and self.missing_witness in self.required_terms
            and missing_class not in source_classes
            and source_classes | {missing_class}
            == {full_witness_class_id(row) for row in self.required_terms}
            and len(source_classes) + 1 == len(self.required_terms)
            and self.source_present == tuple(sorted(
                self.source_present,
                key=lambda row: (
                    row.witness.term_key,
                    full_witness_class_id(row.witness),
                ),
            ))
            and term_sum(self.required_terms) == term_sum(self.produced_terms)
            and self.geometry.witness == self.missing_witness
            and self.ancestry.target_witness == self.missing_witness
            and self.operation_id in self.ancestry.consumer_operation_ids
            and self.provenance_ids == tuple(sorted(set(self.provenance_ids)))
            and self.inverse_operation_ids
            == tuple(sorted(set(self.inverse_operation_ids)))
            and all(valid_id(row) for row in self.inverse_operation_ids)
            # Abstract AND-closure reachability is a measured negative
            # control, not evidence that the owner-coloured source can
            # construct this literal witness.  Either boolean value is legal
            # for an exact one-source-hole arm and remains bound into cut_id.
            and type(self.exact_fixed_reachable) is bool
            and type(self.termkey_fixed_but_full_witness_missing) is bool
            and self.continuation_pairs == tuple(sorted(set(
                self.continuation_pairs
            ))) and len(self.continuation_pairs) == 16
            and all(len(pair) == 2 and all(valid_id(row) for row in pair)
                    for pair in self.continuation_pairs)
            and getattr(self.registry_object, "operation_id", None)
            == self.operation_id
            and tuple(getattr(self.registry_object, "required_terms", ()))
            == self.required_terms
            and tuple(getattr(self.registry_object, "produced_terms", ()))
            == self.produced_terms
            and valid_id(self.cut_id)
            and self.cut_id == stable_digest(self._identity_payload()),
            "A+ entrance cut lost its exact one-hole operation",
        )

    @classmethod
    def create(cls, **values: object) -> "AEntranceCut":
        row = object.__new__(cls)
        for name in (
            "operation_id", "tier", "a_plus_witness", "required_terms",
            "produced_terms", "source_present", "missing_witness", "geometry",
            "ancestry",
            "provenance_ids", "inverse_operation_ids",
            "exact_fixed_reachable", "termkey_fixed_but_full_witness_missing",
            "continuation_pairs", "registry_object",
        ):
            object.__setattr__(row, name, values[name])
        object.__setattr__(row, "cut_id", stable_digest(row._identity_payload()))
        row.__post_init__()
        return row

    @property
    def operation(self) -> object:
        return self.registry_object

    @property
    def missing_witness_class_id(self) -> str:
        return full_witness_class_id(self.missing_witness)

    @property
    def supporting_corners(self) -> tuple[Corner, ...]:
        return self.geometry.supporting_corners

    @property
    def overlap_words(self) -> tuple[str, ...]:
        return self.geometry.overlap_words

    @property
    def visible_cooutput_terms(self) -> tuple[TermWitness, ...]:
        """Literal outputs beside the unique A-class endpoint."""

        return tuple(row for row in self.produced_terms
                     if row != self.a_plus_witness)

    @property
    def continuation_ids(self) -> tuple[str, ...]:
        from u3_plan23_cuts import continuation_identity
        return tuple(sorted(
            continuation_identity(self.cut_id, r1, chart)
            for r1, chart in self.continuation_pairs
        ))

    def _identity_payload(self) -> dict[str, object]:
        return {
            "schema": "plan23_A_entrance_cut_v1",
            "operation_id": self.operation_id,
            "tier": self.tier,
            "A_plus_witness": self.a_plus_witness.to_data(),
            "required_terms": _witness_data(self.required_terms),
            "produced_terms": _witness_data(self.produced_terms),
            "visible_cooutput_terms": _witness_data(
                self.visible_cooutput_terms
            ),
            "source_present": [row.to_data() for row in self.source_present],
            "missing_witness": self.missing_witness.to_data(),
            "missing_witness_class_id": self.missing_witness_class_id,
            "geometry_id": self.geometry.geometry_id,
            "ancestry_id": self.ancestry.ancestry_id,
            "provenance_ids": list(self.provenance_ids),
            "inverse_operation_ids": list(self.inverse_operation_ids),
            "exact_fixed_reachable": self.exact_fixed_reachable,
            "termkey_fixed_but_full_witness_missing": (
                self.termkey_fixed_but_full_witness_missing
            ),
            "continuation_pairs": [list(row)
                                   for row in self.continuation_pairs],
        }

    def _payload(self) -> dict[str, object]:
        return {
            **self._identity_payload(),
            "continuation_ids": list(self.continuation_ids),
        }

    def to_data(self, *, include_literals: bool = True) -> dict[str, object]:
        data = {**self._payload(), "geometry": self.geometry.to_data(),
                "ancestry": self.ancestry.to_data(),
                "cut_id": self.cut_id}
        if not include_literals:
            for key in ("A_plus_witness", "required_terms", "produced_terms",
                        "source_present", "missing_witness", "geometry",
                        "ancestry"):
                data.pop(key, None)
        return data


@dataclass(frozen=True, slots=True)
class StarOrientation:
    """Applicability of one orientation of a pairwise star relation."""

    label: str
    required_terms: tuple[TermWitness, ...]
    produced_terms: tuple[TermWitness, ...]
    source_present: tuple[SourceOwnerBinding, ...]
    missing_terms: tuple[TermWitness, ...]
    collision_columns: tuple[int, ...]
    propagated_owner_union: tuple[str, ...]
    disposition: str
    orientation_id: str

    def __post_init__(self) -> None:
        required = _canonical_witnesses(
            self.required_terms, allow_empty=True, allow_repeated=True,
        )
        produced = _canonical_witnesses(
            self.produced_terms, allow_empty=True, allow_repeated=True,
        )
        required_counts = Counter(
            full_witness_class_id(row) for row in required
        )
        present_counts = Counter(
            full_witness_class_id(row.witness) for row in self.source_present
        )
        missing_counts = Counter(
            full_witness_class_id(row) for row in self.missing_terms
        )
        _require(
            self.label in {"left_to_right", "right_to_left"}
            and self.required_terms == required
            and self.produced_terms == produced
            and self.missing_terms == _canonical_witnesses(
                self.missing_terms, allow_empty=True, allow_repeated=True,
            )
            and self.source_present == tuple(sorted(
                self.source_present,
                key=lambda row: (
                    row.witness.term_key,
                    full_witness_class_id(row.witness),
                ),
            ))
            and all(count == 1 for count in present_counts.values())
            and present_counts + missing_counts == required_counts
            and self.collision_columns == tuple(sorted(set(
                self.collision_columns
            )))
            and self.propagated_owner_union == tuple(sorted(set(
                self.propagated_owner_union
            )))
            and self.disposition in {
                "source_ready", "missing_exact_sources",
                "produced_support_collision", "identity",
            }
            and (self.disposition == "source_ready")
            == (not self.missing_terms and not self.collision_columns
                and bool(required or produced))
            and (self.disposition == "identity") == (not required and not produced)
            and valid_id(self.orientation_id)
            and self.orientation_id == stable_digest(self._payload()),
            "star orientation has a false source-applicability disposition",
        )

    @classmethod
    def create(cls, **values: object) -> "StarOrientation":
        row = object.__new__(cls)
        for name in (
            "label", "required_terms", "produced_terms", "source_present",
            "missing_terms", "collision_columns", "propagated_owner_union",
            "disposition",
        ):
            object.__setattr__(row, name, values[name])
        object.__setattr__(row, "orientation_id", stable_digest(row._payload()))
        row.__post_init__()
        return row

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan23_A_star_orientation_v1",
            "label": self.label,
            "required_terms": _witness_data(self.required_terms),
            "produced_terms": _witness_data(self.produced_terms),
            "source_present": [row.to_data() for row in self.source_present],
            "missing_terms": _witness_data(self.missing_terms),
            "collision_columns": list(self.collision_columns),
            "propagated_owner_union": list(self.propagated_owner_union),
            "disposition": self.disposition,
        }

    def to_data(self) -> dict[str, object]:
        return {**self._payload(), "orientation_id": self.orientation_id}


@dataclass(frozen=True, slots=True)
class AStarRelation:
    """One of the 21 normalized pairwise compositions through ``A+``."""

    cut_ids: tuple[str, str]
    operation_ids: tuple[str, str]
    left_terms: tuple[TermWitness, ...]
    right_terms: tuple[TermWitness, ...]
    orientations: tuple[StarOrientation, StarOrientation]
    algebraic_classification: str
    inherited_operation_ids: tuple[str, ...]
    inverse_padding: bool
    circular_dependency: bool
    related_missing_witness_class_ids: tuple[str, ...]
    provenance_ids: tuple[str, ...]
    relation_id: str

    def __post_init__(self) -> None:
        left = _canonical_witnesses(
            self.left_terms, allow_empty=True, allow_repeated=True,
        )
        right = _canonical_witnesses(
            self.right_terms, allow_empty=True, allow_repeated=True,
        )
        _require(
            self.cut_ids == tuple(sorted(set(self.cut_ids)))
            and len(self.cut_ids) == 2 and all(valid_id(row) for row in self.cut_ids)
            and len(self.operation_ids) == 2
            and all(valid_id(row) for row in self.operation_ids)
            and self.left_terms == left and self.right_terms == right
            and term_sum(left) == term_sum(right)
            and tuple(row.label for row in self.orientations)
            == ("left_to_right", "right_to_left")
            and self.orientations[0].required_terms == left
            and self.orientations[0].produced_terms == right
            and self.orientations[1].required_terms == right
            and self.orientations[1].produced_terms == left
            and self.algebraic_classification in {
                "identity", "inherited_registry_equality",
                "new_exact_relative_relation",
            }
            and (self.algebraic_classification == "identity")
            == (not left and not right)
            and self.inherited_operation_ids == tuple(sorted(set(
                self.inherited_operation_ids
            )))
            and all(valid_id(row) for row in self.inherited_operation_ids)
            and type(self.inverse_padding) is bool
            and type(self.circular_dependency) is bool
            and self.related_missing_witness_class_ids == tuple(sorted(set(
                self.related_missing_witness_class_ids
            )))
            and self.related_missing_witness_class_ids
            and all(valid_id(row)
                    for row in self.related_missing_witness_class_ids)
            and self.provenance_ids == tuple(sorted(set(self.provenance_ids)))
            and valid_id(self.relation_id)
            and self.relation_id == stable_digest(self._payload()),
            "pairwise A-star relation failed exact normalization or replay",
        )

    @classmethod
    def create(cls, **values: object) -> "AStarRelation":
        row = object.__new__(cls)
        for name in (
            "cut_ids", "operation_ids", "left_terms", "right_terms",
            "orientations", "algebraic_classification",
            "inherited_operation_ids", "inverse_padding",
            "circular_dependency", "related_missing_witness_class_ids",
            "provenance_ids",
        ):
            object.__setattr__(row, name, values[name])
        object.__setattr__(row, "relation_id", stable_digest(row._payload()))
        row.__post_init__()
        return row

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan23_A_star_relation_v1",
            "cut_ids": list(self.cut_ids),
            "operation_ids": list(self.operation_ids),
            "left_terms": _witness_data(self.left_terms),
            "right_terms": _witness_data(self.right_terms),
            "orientations": [row.to_data() for row in self.orientations],
            "algebraic_classification": self.algebraic_classification,
            "inherited_operation_ids": list(self.inherited_operation_ids),
            "inverse_padding": self.inverse_padding,
            "circular_dependency": self.circular_dependency,
            "related_missing_witness_class_ids": list(
                self.related_missing_witness_class_ids
            ),
            "provenance_ids": list(self.provenance_ids),
        }

    def to_data(self) -> dict[str, object]:
        return {**self._payload(), "relation_id": self.relation_id}


@dataclass(frozen=True, slots=True)
class CutQuotientClass:
    quotient_kind: str
    quotient_key: str
    member_cut_ids: tuple[str, ...]
    class_id: str

    def __post_init__(self) -> None:
        _require(
            self.quotient_kind in {
                "full_witness", "signed_tensor", "support_column",
                "supporting_corner_family", "oriented_side_equality",
                "provenance_family", "decorated_context_orbit",
            }
            and type(self.quotient_key) is str and self.quotient_key
            and self.member_cut_ids == tuple(sorted(set(self.member_cut_ids)))
            and self.member_cut_ids
            and all(valid_id(row) for row in self.member_cut_ids)
            and valid_id(self.class_id)
            and self.class_id == stable_digest(self._payload()),
            "cut quotient class is malformed",
        )

    @classmethod
    def create(
        cls, quotient_kind: str, quotient_key: str,
        member_cut_ids: Sequence[str],
    ) -> "CutQuotientClass":
        members = tuple(sorted(set(member_cut_ids)))
        payload = {
            "schema": "plan23_cut_quotient_class_v1",
            "quotient_kind": quotient_kind,
            "quotient_key": quotient_key,
            "member_cut_ids": list(members),
        }
        return cls(quotient_kind, quotient_key, members, stable_digest(payload))

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan23_cut_quotient_class_v1",
            "quotient_kind": self.quotient_kind,
            "quotient_key": self.quotient_key,
            "member_cut_ids": list(self.member_cut_ids),
        }

    def to_data(self) -> dict[str, object]:
        return {**self._payload(), "class_id": self.class_id}


@dataclass(frozen=True, slots=True)
class Plan23CutAtlas:
    source_future_id: str
    interface_atlas_id: str
    zero_operation_count: int
    exact_fixed_count: int
    a_plus_witness: TermWitness
    source_terms: tuple[TermWitness, ...]
    source_owner_bindings: tuple[SourceOwnerBinding, ...]
    r1_consumer_operation_ids: tuple[str, ...]
    one_hole_x_item_ids: tuple[str, ...]
    cuts: tuple[AEntranceCut, ...]
    relations: tuple[AStarRelation, ...]
    quotients: tuple[CutQuotientClass, ...]
    decorated_stabilizer_element_ids: tuple[str, ...]
    decorated_context_orbits: tuple[tuple[str, ...], ...]
    interface_atlas: object = field(compare=False, repr=False)
    source_state: object = field(compare=False, repr=False)
    atlas_id: str = ""

    def __post_init__(self) -> None:
        cut_ids = {row.cut_id for row in self.cuts}
        orbit_members = [member for orbit in self.decorated_context_orbits
                         for member in orbit]
        _require(
            valid_id(self.source_future_id) and valid_id(self.interface_atlas_id)
            and self.zero_operation_count == 30_980
            and self.exact_fixed_count == 726
            and self.source_terms == _canonical_witnesses(self.source_terms)
            and len(self.source_terms) == 25
            and self.source_owner_bindings == tuple(sorted(
                self.source_owner_bindings,
                key=lambda row: (
                    row.witness.term_key,
                    full_witness_class_id(row.witness),
                ),
            ))
            and len(self.source_owner_bindings) == 25
            and self.r1_consumer_operation_ids == tuple(sorted(set(
                self.r1_consumer_operation_ids
            ))) and len(self.r1_consumer_operation_ids) == 4
            and self.one_hole_x_item_ids == tuple(sorted(set(
                self.one_hole_x_item_ids
            ))) and len(self.one_hole_x_item_ids) == 4
            and self.cuts == tuple(sorted(self.cuts,
                                          key=lambda row: row.operation_id))
            and len(self.cuts) == len(cut_ids) == 7
            and all(
                full_witness_class_id(row.a_plus_witness)
                == full_witness_class_id(self.a_plus_witness)
                for row in self.cuts
            )
            and self.relations == tuple(sorted(
                self.relations, key=lambda row: row.cut_ids,
            )) and len(self.relations) == 21
            and {member for row in self.relations for member in row.cut_ids}
            == cut_ids
            and self.quotients == tuple(sorted(
                self.quotients,
                key=lambda row: (row.quotient_kind, row.quotient_key),
            ))
            and self.decorated_stabilizer_element_ids
            == tuple(sorted(set(self.decorated_stabilizer_element_ids)))
            and self.decorated_stabilizer_element_ids
            and all(valid_id(row)
                    for row in self.decorated_stabilizer_element_ids)
            and self.decorated_context_orbits == tuple(sorted(
                (tuple(sorted(set(orbit)))
                 for orbit in self.decorated_context_orbits),
            ))
            and sorted(orbit_members) == sorted(cut_ids)
            and len(orbit_members) == len(set(orbit_members))
            and valid_id(self.atlas_id)
            and self.atlas_id == stable_digest(self._payload()),
            "Plan-23 cut atlas is incomplete or has a false quotient",
        )

    @classmethod
    def create(cls, **values: object) -> "Plan23CutAtlas":
        row = object.__new__(cls)
        for name in (
            "source_future_id", "interface_atlas_id", "zero_operation_count",
            "exact_fixed_count", "a_plus_witness", "source_terms",
            "source_owner_bindings", "r1_consumer_operation_ids",
            "one_hole_x_item_ids", "cuts", "relations", "quotients",
            "decorated_stabilizer_element_ids", "decorated_context_orbits",
            "interface_atlas", "source_state",
        ):
            object.__setattr__(row, name, values[name])
        object.__setattr__(row, "atlas_id", stable_digest(row._payload()))
        row.__post_init__()
        return row

    @property
    def operation_by_id(self) -> Mapping[str, object]:
        return {row.operation_id: row.registry_object for row in self.cuts}

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan23_cut_atlas_v1",
            "source_future_id": self.source_future_id,
            "interface_atlas_id": self.interface_atlas_id,
            "zero_operation_count": self.zero_operation_count,
            "exact_fixed_count": self.exact_fixed_count,
            "A_plus_witness": self.a_plus_witness.to_data(),
            "source_terms": _witness_data(self.source_terms),
            "source_owner_bindings": [
                row.to_data() for row in self.source_owner_bindings
            ],
            "R1_consumer_operation_ids": list(
                self.r1_consumer_operation_ids
            ),
            "one_hole_X_item_ids": list(self.one_hole_x_item_ids),
            "cuts": [row.to_data() for row in self.cuts],
            "relations": [row.to_data() for row in self.relations],
            "quotients": [row.to_data() for row in self.quotients],
            "decorated_stabilizer_element_ids": list(
                self.decorated_stabilizer_element_ids
            ),
            "decorated_context_orbits": [list(row)
                                           for row in self.decorated_context_orbits],
        }

    def to_data(self, *, include_rows: bool = True) -> dict[str, object]:
        # This formal seven-potential layer is deliberately derived at the
        # report boundary and remains separate from the 21 operational
        # relations above.  The atlas ID already binds every literal cut
        # side from which these counters are rebuilt.
        from u3_plan23_cuts import _potential_cocycle_summary

        potential_cocycle = _potential_cocycle_summary(self.cuts)
        cooutput_counts = tuple(
            len(row.visible_cooutput_terms) for row in self.cuts
        )
        data = {**self._payload(), "cut_count": len(self.cuts),
                "pairwise_relation_count": len(self.relations),
                "continuation_count": sum(len(row.continuation_ids)
                                          for row in self.cuts),
                **potential_cocycle,
                "visible_cooutput_count_histogram": {
                    str(count): cooutput_counts.count(count)
                    for count in sorted(set(cooutput_counts))
                },
                "quotient_counts": {
                    kind: sum(row.quotient_kind == kind
                              for row in self.quotients)
                    for kind in sorted({row.quotient_kind
                                        for row in self.quotients})
                },
                "decorated_stabilizer_order": len(
                    self.decorated_stabilizer_element_ids
                ),
                # Keep the scientific seven-set observable even in the
                # compact steering report.  These are comparisons for an
                # independent reconstruction, not fixture authority.
                "cut_summary_rows": [
                    {
                        "cut_id": row.cut_id,
                        "operation_id": row.operation_id,
                        "missing_witness_class_id": (
                            row.missing_witness_class_id
                        ),
                        "A_plus_output_witness_id": (
                            row.a_plus_witness.term_sha256
                        ),
                        "A_plus_output_witness_class_id": (
                            full_witness_class_id(row.a_plus_witness)
                        ),
                        "visible_cooutput_count": len(
                            row.visible_cooutput_terms
                        ),
                        "visible_cooutput_witness_ids": [
                            witness.term_sha256
                            for witness in row.visible_cooutput_terms
                        ],
                    }
                    for row in self.cuts
                ],
                "atlas_id": self.atlas_id}
        if not include_rows:
            data.update({
                "cut_rows_sha256": stable_digest(data["cuts"]),
                "relation_rows_sha256": stable_digest(data["relations"]),
                "quotient_rows_sha256": stable_digest(data["quotients"]),
                "cuts": [], "relations": [], "quotients": [],
                "source_terms": [], "source_owner_bindings": [],
            })
        return data


# Phase-4-facing records live here so the signing search and the cut compiler
# share one literal target vocabulary without editing each other's modules.
@dataclass(frozen=True, slots=True)
class TargetShellDescriptor:
    target_witness: TermWitness
    cut_ids: tuple[str, ...]
    supporting_corners: tuple[Corner, ...]
    overlap_words: tuple[str, ...]
    relation_weights: tuple[int, ...]
    signing_domain: str
    orientation_scope: str
    maximum_new_atoms: int
    maximum_inherited_connectors: int
    maximum_peak_weight: int
    shell_id: str

    def __post_init__(self) -> None:
        _canonical_corners(self.supporting_corners)
        _require(
            self.cut_ids == tuple(sorted(set(self.cut_ids))) and self.cut_ids
            and all(valid_id(row) for row in self.cut_ids)
            and len(self.overlap_words) == len(self.supporting_corners)
            and self.relation_weights == tuple(sorted(set(
                self.relation_weights
            ))) and self.relation_weights
            and all(row in {3, 4} for row in self.relation_weights)
            and self.signing_domain in {"unit_integral", "rational"}
            and type(self.orientation_scope) is str and self.orientation_scope
            and type(self.maximum_new_atoms) is int
            and 1 <= self.maximum_new_atoms <= 2
            and type(self.maximum_inherited_connectors) is int
            and 0 <= self.maximum_inherited_connectors <= 1
            and type(self.maximum_peak_weight) is int
            and self.maximum_peak_weight >= 25
            and valid_id(self.shell_id)
            and self.shell_id == stable_digest(self._payload()),
            "target signing shell descriptor is malformed",
        )

    @classmethod
    def create(cls, **values: object) -> "TargetShellDescriptor":
        row = object.__new__(cls)
        for name in (
            "target_witness", "cut_ids", "supporting_corners",
            "overlap_words", "relation_weights", "signing_domain",
            "orientation_scope", "maximum_new_atoms",
            "maximum_inherited_connectors", "maximum_peak_weight",
        ):
            object.__setattr__(row, name, values[name])
        object.__setattr__(row, "shell_id", stable_digest(row._payload()))
        row.__post_init__()
        return row

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan23_target_shell_v1",
            "target_witness": self.target_witness.to_data(),
            "target_witness_class_id": full_witness_class_id(
                self.target_witness
            ),
            "cut_ids": list(self.cut_ids),
            "supporting_corners": [[list(pair) for pair in corner]
                                    for corner in self.supporting_corners],
            "overlap_words": list(self.overlap_words),
            "relation_weights": list(self.relation_weights),
            "signing_domain": self.signing_domain,
            "orientation_scope": self.orientation_scope,
            "maximum_new_atoms": self.maximum_new_atoms,
            "maximum_inherited_connectors": self.maximum_inherited_connectors,
            "maximum_peak_weight": self.maximum_peak_weight,
        }

    def to_data(self) -> dict[str, object]:
        return {**self._payload(), "shell_id": self.shell_id}


@dataclass(frozen=True, slots=True)
class TargetAtomIncidence:
    shell_id: str
    cut_ids: tuple[str, ...]
    target_witness: TermWitness
    source_corner: Corner
    overlap_word: str
    atom_index: int
    relation_weight: int
    support_id: str
    match_disposition: str
    required_terms: tuple[TermWitness, ...]
    produced_terms: tuple[TermWitness, ...]
    source_present: tuple[SourceOwnerBinding, ...]
    missing_from_source: tuple[TermWitness, ...]
    extra_produced_terms: tuple[TermWitness, ...]
    signing: tuple[int, ...]
    orientation: str
    provenance_ids: tuple[str, ...]
    exact_zero: bool
    candidate_id: str

    def __post_init__(self) -> None:
        required = _canonical_witnesses(self.required_terms, allow_empty=True)
        produced = _canonical_witnesses(self.produced_terms, allow_empty=True)
        _require(
            valid_id(self.shell_id) and valid_id(self.support_id)
            and self.cut_ids == tuple(sorted(set(self.cut_ids))) and self.cut_ids
            and type(self.atom_index) is int and self.atom_index >= 0
            and self.relation_weight in {3, 4}
            and self.match_disposition in {
                "exact_full_witness", "gauge_equivalent", "termkey_only",
                "support_only", "no_incidence",
            }
            and self.required_terms == required and self.produced_terms == produced
            and self.missing_from_source == _canonical_witnesses(
                self.missing_from_source, allow_empty=True,
            )
            and self.extra_produced_terms == _canonical_witnesses(
                self.extra_produced_terms, allow_empty=True,
            )
            and self.signing and all(row in {-1, 1} for row in self.signing)
            and self.orientation in {"toward_target", "away_from_target"}
            and self.provenance_ids == tuple(sorted(set(self.provenance_ids)))
            and type(self.exact_zero) is bool
            and (not self.exact_zero or term_sum(required) == term_sum(produced))
            and valid_id(self.candidate_id)
            and self.candidate_id == stable_digest(self._payload()),
            "target atom incidence is malformed or not exact",
        )

    @classmethod
    def create(cls, **values: object) -> "TargetAtomIncidence":
        row = object.__new__(cls)
        for name in (
            "shell_id", "cut_ids", "target_witness", "source_corner",
            "overlap_word", "atom_index", "relation_weight", "support_id",
            "match_disposition", "required_terms", "produced_terms",
            "source_present", "missing_from_source", "extra_produced_terms",
            "signing", "orientation", "provenance_ids", "exact_zero",
        ):
            object.__setattr__(row, name, values[name])
        object.__setattr__(row, "candidate_id", stable_digest(row._payload()))
        row.__post_init__()
        return row

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan23_target_atom_incidence_v1",
            "shell_id": self.shell_id, "cut_ids": list(self.cut_ids),
            "target_witness": self.target_witness.to_data(),
            "source_corner": [list(pair) for pair in self.source_corner],
            "overlap_word": self.overlap_word, "atom_index": self.atom_index,
            "relation_weight": self.relation_weight,
            "support_id": self.support_id,
            "match_disposition": self.match_disposition,
            "required_terms": _witness_data(self.required_terms),
            "produced_terms": _witness_data(self.produced_terms),
            "source_present": [row.to_data() for row in self.source_present],
            "missing_from_source": _witness_data(self.missing_from_source),
            "extra_produced_terms": _witness_data(self.extra_produced_terms),
            "signing": list(self.signing), "orientation": self.orientation,
            "provenance_ids": list(self.provenance_ids),
            "exact_zero": self.exact_zero,
        }

    def to_data(self) -> dict[str, object]:
        return {**self._payload(), "candidate_id": self.candidate_id}


@dataclass(frozen=True, slots=True)
class SynthesisCursor:
    shell_id: str
    schedule_sha256: str
    next_ordinal: int
    next_candidate_id: str
    processed_count: int
    processed_prefix_sha256: str
    maximum_candidates: int
    stop_reason: str
    cursor_id: str

    def __post_init__(self) -> None:
        _require(
            all(valid_id(row) for row in (
                self.shell_id, self.schedule_sha256, self.next_candidate_id,
                self.processed_prefix_sha256,
            ))
            and type(self.next_ordinal) is int and self.next_ordinal >= 0
            and self.processed_count == self.next_ordinal
            and type(self.maximum_candidates) is int
            # The only synthesis transaction implemented in Plan 23 is a
            # candidate-prefix transaction.  Bind its declared cap to the
            # exact processed boundary; accepting a larger recomputed cap
            # would make the cursor describe work that was never visited.
            and self.maximum_candidates == self.processed_count
            and self.stop_reason == "maximum_candidates"
            and valid_id(self.cursor_id)
            and self.cursor_id == stable_digest(self._payload()),
            "target-synthesis cursor is not inclusive or payload-bound",
        )

    @classmethod
    def create(cls, **values: object) -> "SynthesisCursor":
        row = object.__new__(cls)
        for name in (
            "shell_id", "schedule_sha256", "next_ordinal",
            "next_candidate_id", "processed_count",
            "processed_prefix_sha256", "maximum_candidates", "stop_reason",
        ):
            object.__setattr__(row, name, values[name])
        object.__setattr__(row, "cursor_id", stable_digest(row._payload()))
        row.__post_init__()
        return row

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan23_synthesis_cursor_v1",
            "shell_id": self.shell_id,
            "schedule_sha256": self.schedule_sha256,
            "next_ordinal": self.next_ordinal,
            "next_candidate_id": self.next_candidate_id,
            "processed_count": self.processed_count,
            "processed_prefix_sha256": self.processed_prefix_sha256,
            "maximum_candidates": self.maximum_candidates,
            "stop_reason": self.stop_reason,
        }

    def to_data(self) -> dict[str, object]:
        return {**self._payload(), "cursor_id": self.cursor_id}


@dataclass(frozen=True, slots=True)
class TargetSynthesisResult:
    shells: tuple[TargetShellDescriptor, ...]
    incidences: tuple[TargetAtomIncidence, ...]
    disposition_counts: tuple[tuple[str, int], ...]
    selected_candidate_ids: tuple[str, ...]
    cursor: SynthesisCursor | None
    result_id: str

    def __post_init__(self) -> None:
        _require(
            self.shells == tuple(sorted(self.shells, key=lambda row: row.shell_id))
            and self.shells
            and self.incidences == tuple(sorted(
                self.incidences, key=lambda row: row.candidate_id,
            ))
            and self.disposition_counts == tuple(sorted(
                self.disposition_counts
            ))
            and all(type(count) is int and count >= 0
                    for _, count in self.disposition_counts)
            and self.selected_candidate_ids == tuple(sorted(set(
                self.selected_candidate_ids
            )))
            and set(self.selected_candidate_ids)
            <= {row.candidate_id for row in self.incidences}
            and (self.cursor is None
                 or self.cursor.shell_id in {row.shell_id for row in self.shells})
            and valid_id(self.result_id)
            and self.result_id == stable_digest(self._payload()),
            "target-synthesis result is inconsistent with its rows or cursor",
        )

    @classmethod
    def create(cls, **values: object) -> "TargetSynthesisResult":
        row = object.__new__(cls)
        for name in (
            "shells", "incidences", "disposition_counts",
            "selected_candidate_ids", "cursor",
        ):
            object.__setattr__(row, name, values[name])
        object.__setattr__(row, "result_id", stable_digest(row._payload()))
        row.__post_init__()
        return row

    @property
    def complete(self) -> bool:
        return self.cursor is None

    @property
    def candidates(self) -> tuple[TargetAtomIncidence, ...]:
        """Compatibility name for the complete incidence population."""

        return self.incidences

    @property
    def constructors(self) -> tuple[TargetAtomIncidence, ...]:
        """Return literal source-ready exact/gauge target orientations."""

        return tuple(row for row in self.incidences
                     if row.match_disposition in {
                         "exact_full_witness", "gauge_equivalent",
                     }
                     and row.orientation == "toward_target"
                     and not row.missing_from_source
                     and row.exact_zero)

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan23_target_synthesis_result_v1",
            "shells": [row.to_data() for row in self.shells],
            "incidences": [row.to_data() for row in self.incidences],
            "disposition_counts": [list(row) for row in self.disposition_counts],
            "selected_candidate_ids": list(self.selected_candidate_ids),
            "cursor": None if self.cursor is None else self.cursor.to_data(),
        }

    def to_data(self, *, include_rows: bool = True) -> dict[str, object]:
        data = {**self._payload(), "complete": self.complete,
                "result_id": self.result_id}
        if not include_rows:
            data["incidence_rows_sha256"] = stable_digest(data["incidences"])
            data["incidences"] = []
        return data


__all__ = [
    "AEntranceCut", "AStarRelation", "Corner", "CutAncestry", "CutGeometry",
    "CutQuotientClass", "PLAN23_SCHEMA_VERSION", "Plan23CutAtlas",
    "Plan23RecordError", "StarOrientation", "SynthesisCursor",
    "TargetAtomIncidence", "TargetShellDescriptor", "TargetSynthesisResult",
    "valid_id",
]
