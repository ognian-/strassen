#!/usr/bin/env python3
"""Finite diagonal-sandwich action census for Plan 22.

The signed middle-factor ``K4`` discovered by Plan 21 has an abstract vertex
switch, but a switch of the middle support is not automatically an action on
the complete factor-bearing coordinate state.  This module exhausts all 512
diagonal ``+/-1`` sandwich triples and keeps those two questions separate.

Every row acts literally on all three rank-one factors, all 729 tensor cells,
the 12 registered K4 witnesses, the complete named 25-term source with its
owners, the open boundary, the exact defect trace, and the registered repair
direction.  Only a full signed-K4 switch which also fixes that entire port
context is a ``full_port_lift``.  In particular, the evident
``P=R=diag(-1,1,1), Q=I`` middle-support switch is retained as a negative
control and never promoted as a coordinate action.
"""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass, field
from functools import lru_cache
from itertools import product
from typing import Iterable, Sequence

from exact_linalg import Z
from plan14_records import SparseEntries, flatten_tensor_entries
from plan17_records import TermWitness, term_sum
from tensor_scheme import MatrixFormat, RankOneTerm
from u3_anchor import fixed_anchor
from u3_branch import stable_digest
from u3_plan18_cover import DefectProfile, defect_profile, witness_from_rank_one
from u3_plan21_grammar import (
    NamedBindings,
    SignedK4Context,
    WitnessClass,
    compile_named_bindings,
    compile_next_context_steering,
    witness_class,
)


class Plan22ActionError(ValueError):
    """A diagonal action or its complete-context replay is malformed."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise Plan22ActionError(message)


def _valid_id(value: object) -> bool:
    return (
        type(value) is str and len(value) == 64
        and all(character in "0123456789abcdef" for character in value)
    )


def _sparse_data(value: SparseEntries) -> list[list[int]]:
    return [list(row) for row in value]


def _class_data(value: WitnessClass) -> dict[str, object]:
    return value.to_data()


def _class_side(values: Iterable[TermWitness]) -> tuple[WitnessClass, ...]:
    return tuple(sorted(witness_class(row) for row in values))


def _profile_digest(value: DefectProfile) -> str:
    return stable_digest({
        "schema": "plan22_diagonal_action_defect_profile_v1",
        "profile": value.to_data(include_trace=True),
    })


@dataclass(frozen=True, slots=True)
class DiagonalSandwichAction:
    """One raw diagonal sign triple and its two exact action quotients."""

    ordinal: int
    p_signs: tuple[int, int, int]
    q_signs: tuple[int, int, int]
    r_signs: tuple[int, int, int]
    factor_sign_maps: tuple[
        tuple[int, ...], tuple[int, ...], tuple[int, ...]
    ]
    factor_map_id: str
    tensor_action_id: str
    action_id: str

    def __post_init__(self) -> None:
        factor_maps = self._factor_maps(
            self.p_signs, self.q_signs, self.r_signs,
        )
        factor_payload = {
            "schema": "plan22_diagonal_factor_map_v1",
            "factor_sign_maps": [list(row) for row in factor_maps],
        }
        tensor_payload = {
            "schema": "plan22_diagonal_tensor_action_v1",
            "cell_signs": list(self.cell_signs),
        }
        payload = self._payload()
        _require(
            type(self.ordinal) is int and 0 <= self.ordinal < 512
            and all(
                type(row) is tuple and len(row) == 3
                and set(row) <= {-1, 1}
                for row in (self.p_signs, self.q_signs, self.r_signs)
            )
            and self.factor_sign_maps == factor_maps
            and all(len(row) == 9 and set(row) <= {-1, 1}
                    for row in self.factor_sign_maps)
            and self.factor_map_id == stable_digest(factor_payload)
            and self.tensor_action_id == stable_digest(tensor_payload)
            and self.action_id == stable_digest(payload),
            "diagonal sandwich action is malformed or stale",
        )

    @staticmethod
    def _factor_maps(
        p_signs: Sequence[int], q_signs: Sequence[int],
        r_signs: Sequence[int],
    ) -> tuple[tuple[int, ...], tuple[int, ...], tuple[int, ...]]:
        # For +/-1 diagonals inverse and transpose leave the signs unchanged.
        a = tuple(p_signs[i] * q_signs[j]
                  for i in range(3) for j in range(3))
        b = tuple(q_signs[i] * r_signs[j]
                  for i in range(3) for j in range(3))
        c = tuple(p_signs[i] * r_signs[j]
                  for i in range(3) for j in range(3))
        return a, b, c

    @property
    def cell_signs(self) -> tuple[int, ...]:
        a, b, c = self.factor_sign_maps
        return tuple(a[ia] * b[ib] * c[ic]
                     for ia in range(9)
                     for ib in range(9)
                     for ic in range(9))

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan22_raw_diagonal_sandwich_action_v1",
            "ordinal": self.ordinal,
            "P": list(self.p_signs),
            "Q": list(self.q_signs),
            "R": list(self.r_signs),
            "factor_map_id": self.factor_map_id,
            "tensor_action_id": self.tensor_action_id,
        }

    @classmethod
    def create(
        cls, ordinal: int, p_signs: tuple[int, int, int],
        q_signs: tuple[int, int, int], r_signs: tuple[int, int, int],
    ) -> "DiagonalSandwichAction":
        maps = cls._factor_maps(p_signs, q_signs, r_signs)
        factor_map_id = stable_digest({
            "schema": "plan22_diagonal_factor_map_v1",
            "factor_sign_maps": [list(row) for row in maps],
        })
        cell_signs = tuple(
            maps[0][ia] * maps[1][ib] * maps[2][ic]
            for ia in range(9) for ib in range(9) for ic in range(9)
        )
        tensor_action_id = stable_digest({
            "schema": "plan22_diagonal_tensor_action_v1",
            "cell_signs": list(cell_signs),
        })
        payload = {
            "schema": "plan22_raw_diagonal_sandwich_action_v1",
            "ordinal": ordinal,
            "P": list(p_signs), "Q": list(q_signs), "R": list(r_signs),
            "factor_map_id": factor_map_id,
            "tensor_action_id": tensor_action_id,
        }
        return cls(
            ordinal, p_signs, q_signs, r_signs, maps,
            factor_map_id, tensor_action_id, stable_digest(payload),
        )

    def to_data(self, *, include_cell_signs: bool = False) -> dict[str, object]:
        data = {
            **self._payload(),
            "factor_sign_maps": [list(row) for row in self.factor_sign_maps],
            "action_id": self.action_id,
        }
        if include_cell_signs:
            data["cell_signs"] = list(self.cell_signs)
        return data


@dataclass(frozen=True, slots=True)
class OwnedTermImage:
    """One source occurrence transported with its immutable owner labels."""

    source: TermWitness
    image: TermWitness
    owners: tuple[str, ...]
    origin: str

    def __post_init__(self) -> None:
        _require(
            type(self.source) is type(self.image) is TermWitness
            and self.source.column == self.image.column
            and self.owners == tuple(sorted(set(self.owners)))
            and bool(self.owners)
            and type(self.origin) is str and bool(self.origin),
            "owned diagonal image lost its literal occurrence context",
        )

    @property
    def changed(self) -> bool:
        return witness_class(self.source) != witness_class(self.image)

    def to_data(self, *, include_literals: bool = False) -> dict[str, object]:
        data: dict[str, object] = {
            "column": self.source.column,
            "source_witness_id": self.source.term_sha256,
            "image_witness_id": self.image.term_sha256,
            "source_class": _class_data(witness_class(self.source)),
            "image_class": _class_data(witness_class(self.image)),
            "owners": list(self.owners),
            "origin": self.origin,
            "changed": self.changed,
        }
        if include_literals:
            data["source"] = self.source.to_data()
            data["image"] = self.image.to_data()
        return data


@dataclass(frozen=True, slots=True)
class ActionRow:
    """Complete full-context disposition of one raw diagonal action."""

    action: DiagonalSandwichAction
    target_preserved: bool
    desired_middle_switch: bool
    k4_images: tuple[TermWitness, ...] = field(repr=False)
    k4_image_match_ids: tuple[str | None, ...]
    full_k4_bijection: bool
    maps_base_to_alternate: bool
    maps_alternate_to_base: bool
    source_images: tuple[OwnedTermImage, ...] = field(repr=False)
    source_changed_columns: tuple[int, ...]
    outside_k4_changed_columns: tuple[int, ...]
    anchor_changed_columns: tuple[int, ...]
    boundary_image: SparseEntries = field(repr=False)
    boundary_fixed: bool
    image_profile: DefectProfile = field(compare=False, repr=False)
    defect_cell_sets_fixed: bool
    defect_trace_covariant: bool
    defect_trace_fixed: bool
    repair_required_images: tuple[TermWitness, ...] = field(repr=False)
    repair_produced_images: tuple[TermWitness, ...] = field(repr=False)
    repair_equation_replayed: bool
    repair_fixed: bool
    port_context_fixed: bool
    classification: str
    row_id: str

    def __post_init__(self) -> None:
        changed = tuple(row.source.column for row in self.source_images
                        if row.changed)
        payload = self._payload()
        _require(
            type(self.action) is DiagonalSandwichAction
            and self.target_preserved is True
            and len(self.k4_images) == len(self.k4_image_match_ids) == 12
            and len(self.source_images) == 25
            and self.source_changed_columns == tuple(sorted(changed))
            and self.outside_k4_changed_columns
            == tuple(sorted(set(self.outside_k4_changed_columns)))
            and set(self.outside_k4_changed_columns)
            <= set(self.source_changed_columns)
            and self.anchor_changed_columns
            == tuple(sorted(set(self.anchor_changed_columns)))
            and set(self.anchor_changed_columns)
            <= set(self.source_changed_columns)
            and self.boundary_image == tuple(sorted(self.boundary_image))
            and type(self.image_profile) is DefectProfile
            and self.defect_trace_covariant is True
            and self.repair_equation_replayed is True
            and self.classification in {
                "full_port_stabilizer", "relative_lift", "incompatible",
            }
            and (
                (self.classification == "full_port_stabilizer"
                 and self.full_k4_switch and self.port_context_fixed)
                or (self.classification == "relative_lift"
                    and self.full_k4_switch and not self.port_context_fixed)
                or (self.classification == "incompatible"
                    and not self.full_k4_switch)
            )
            and _valid_id(self.row_id)
            and self.row_id == stable_digest(payload),
            "diagonal action row is incomplete or misclassified",
        )

    @property
    def full_k4_switch(self) -> bool:
        return (
            self.full_k4_bijection
            and self.maps_base_to_alternate
            and self.maps_alternate_to_base
        )

    @property
    def full_port_lift(self) -> bool:
        return self.classification == "full_port_stabilizer"

    @property
    def outside_k4_damage_count(self) -> int:
        return len(self.outside_k4_changed_columns)

    @property
    def damage_score(self) -> tuple[int, int, int, int, int]:
        return (
            self.outside_k4_damage_count,
            len(self.anchor_changed_columns),
            len(self.source_changed_columns),
            0 if self.boundary_fixed else 1,
            0 if self.repair_fixed else 1,
        )

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan22_diagonal_action_row_v1",
            "action_id": self.action.action_id,
            "target_preserved": self.target_preserved,
            "desired_middle_switch": self.desired_middle_switch,
            "k4_image_witness_ids": [row.term_sha256
                                      for row in self.k4_images],
            "k4_image_match_ids": list(self.k4_image_match_ids),
            "full_k4_bijection": self.full_k4_bijection,
            "maps_base_to_alternate": self.maps_base_to_alternate,
            "maps_alternate_to_base": self.maps_alternate_to_base,
            "source_image_witness_ids": [row.image.term_sha256
                                          for row in self.source_images],
            "source_owners": [list(row.owners) for row in self.source_images],
            "source_origins": [row.origin for row in self.source_images],
            "source_changed_columns": list(self.source_changed_columns),
            "outside_k4_changed_columns": list(
                self.outside_k4_changed_columns
            ),
            "anchor_changed_columns": list(self.anchor_changed_columns),
            "boundary_image": _sparse_data(self.boundary_image),
            "boundary_fixed": self.boundary_fixed,
            "image_profile_id": _profile_digest(self.image_profile),
            "defect_cell_sets_fixed": self.defect_cell_sets_fixed,
            "defect_trace_covariant": self.defect_trace_covariant,
            "defect_trace_fixed": self.defect_trace_fixed,
            "repair_required_image_ids": [row.term_sha256
                                           for row in self.repair_required_images],
            "repair_produced_image_ids": [row.term_sha256
                                           for row in self.repair_produced_images],
            "repair_equation_replayed": self.repair_equation_replayed,
            "repair_fixed": self.repair_fixed,
            "port_context_fixed": self.port_context_fixed,
            "classification": self.classification,
        }

    def to_data(self, *, include_literals: bool = False) -> dict[str, object]:
        data: dict[str, object] = {
            **self._payload(),
            "action": self.action.to_data(
                include_cell_signs=include_literals
            ),
            "full_k4_switch": self.full_k4_switch,
            "full_port_lift": self.full_port_lift,
            "outside_k4_damage_count": self.outside_k4_damage_count,
            "damage_score": list(self.damage_score),
            "row_id": self.row_id,
        }
        if include_literals:
            data.update({
                "k4_images": [row.to_data() for row in self.k4_images],
                "source_images": [row.to_data(include_literals=True)
                                  for row in self.source_images],
                "image_profile": self.image_profile.to_data(
                    include_trace=True
                ),
                "repair_required_images": [
                    row.to_data() for row in self.repair_required_images
                ],
                "repair_produced_images": [
                    row.to_data() for row in self.repair_produced_images
                ],
            })
        return data


@dataclass(frozen=True, slots=True)
class ActionCensus:
    """The complete 512-row diagonal action classification."""

    rows: tuple[ActionRow, ...] = field(repr=False)
    canonical_factor_map_count: int
    canonical_witness_action_count: int
    desired_middle_switch_rows: tuple[ActionRow, ...] = field(repr=False)
    full_k4_switch_rows: tuple[ActionRow, ...] = field(repr=False)
    full_port_lifts: tuple[ActionRow, ...] = field(repr=False)
    relative_lifts: tuple[ActionRow, ...] = field(repr=False)
    port_stabilizer_rows: tuple[ActionRow, ...] = field(repr=False)
    minimum_damage_rows: tuple[ActionRow, ...] = field(repr=False)
    minimum_damage_authorizes_synthesis: bool
    evident_negative_control: ActionRow
    census_id: str

    def __post_init__(self) -> None:
        expected_middle = tuple(row for row in self.rows
                                if row.desired_middle_switch)
        expected_k4 = tuple(row for row in self.rows if row.full_k4_switch)
        expected_full = tuple(row for row in self.rows if row.full_port_lift)
        expected_relative = tuple(
            row for row in self.rows if row.classification == "relative_lift"
        )
        expected_port = tuple(row for row in self.rows
                              if row.port_context_fixed)
        damage_pool = expected_relative or expected_middle
        minimum_score = min((row.damage_score for row in damage_pool),
                            default=None)
        expected_minimum = tuple(
            row for row in damage_pool if row.damage_score == minimum_score
        )
        payload = self._payload()
        expected_sign_rows = tuple(product((-1, 1), repeat=9))
        _require(
            len(self.rows) == 512
            and tuple(row.action.ordinal for row in self.rows)
            == tuple(range(512))
            and tuple(
                row.action.p_signs + row.action.q_signs + row.action.r_signs
                for row in self.rows
            ) == expected_sign_rows
            and len({row.action.action_id for row in self.rows}) == 512
            and self.canonical_factor_map_count
            == len({row.action.factor_map_id for row in self.rows})
            and self.canonical_witness_action_count
            == len({row.action.tensor_action_id for row in self.rows})
            and self.desired_middle_switch_rows == expected_middle
            and self.full_k4_switch_rows == expected_k4
            and self.full_port_lifts == expected_full
            and self.relative_lifts == expected_relative
            and self.port_stabilizer_rows == expected_port
            and self.minimum_damage_rows == expected_minimum
            and self.minimum_damage_authorizes_synthesis
            is bool(expected_relative)
            and self.evident_negative_control.action.p_signs == (-1, 1, 1)
            and self.evident_negative_control.action.q_signs == (1, 1, 1)
            and self.evident_negative_control.action.r_signs == (-1, 1, 1)
            and self.evident_negative_control.desired_middle_switch
            and not self.evident_negative_control.full_port_lift
            and _valid_id(self.census_id)
            and self.census_id == stable_digest(payload),
            "diagonal action census is incomplete or stale",
        )

    @property
    def raw_action_count(self) -> int:
        return len(self.rows)

    @property
    def classification_histogram(self) -> dict[str, int]:
        return dict(sorted(Counter(
            row.classification for row in self.rows
        ).items()))

    @property
    def source_changed_count_histogram(self) -> dict[int, int]:
        return dict(sorted(Counter(
            len(row.source_changed_columns) for row in self.rows
        ).items()))

    @property
    def anchor_changed_count_histogram(self) -> dict[int, int]:
        return dict(sorted(Counter(
            len(row.anchor_changed_columns) for row in self.rows
        ).items()))

    @property
    def k4_full_match_count_histogram(self) -> dict[int, int]:
        return dict(sorted(Counter(
            sum(value is not None for value in row.k4_image_match_ids)
            for row in self.rows
        ).items()))

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan22_diagonal_action_census_v1",
            "raw_row_ids": [row.row_id for row in self.rows],
            "canonical_factor_map_count": self.canonical_factor_map_count,
            "canonical_witness_action_count": (
                self.canonical_witness_action_count
            ),
            "desired_middle_switch_row_ids": [
                row.row_id for row in self.desired_middle_switch_rows
            ],
            "full_k4_switch_row_ids": [
                row.row_id for row in self.full_k4_switch_rows
            ],
            "full_port_lift_row_ids": [
                row.row_id for row in self.full_port_lifts
            ],
            "relative_lift_row_ids": [
                row.row_id for row in self.relative_lifts
            ],
            "port_stabilizer_row_ids": [
                row.row_id for row in self.port_stabilizer_rows
            ],
            "minimum_damage_row_ids": [
                row.row_id for row in self.minimum_damage_rows
            ],
            "minimum_damage_authorizes_synthesis": (
                self.minimum_damage_authorizes_synthesis
            ),
            "evident_negative_control_row_id": (
                self.evident_negative_control.row_id
            ),
        }

    def to_data(self, *, include_rows: bool = False) -> dict[str, object]:
        data: dict[str, object] = {
            **self._payload(),
            "raw_action_count": self.raw_action_count,
            "classification_histogram": self.classification_histogram,
            "factor_map_raw_multiplicity_histogram": dict(sorted(Counter(
                Counter(row.action.factor_map_id
                        for row in self.rows).values()
            ).items())),
            "witness_action_raw_multiplicity_histogram": dict(sorted(Counter(
                Counter(row.action.tensor_action_id
                        for row in self.rows).values()
            ).items())),
            "desired_middle_switch_count": len(
                self.desired_middle_switch_rows
            ),
            "full_k4_switch_count": len(self.full_k4_switch_rows),
            "full_k4_bijection_count": sum(
                row.full_k4_bijection for row in self.rows
            ),
            "base_to_alternate_count": sum(
                row.maps_base_to_alternate for row in self.rows
            ),
            "alternate_to_base_count": sum(
                row.maps_alternate_to_base for row in self.rows
            ),
            "full_port_lift_count": len(self.full_port_lifts),
            "relative_lift_count": len(self.relative_lifts),
            "port_stabilizer_count": len(self.port_stabilizer_rows),
            "minimum_damage_count": len(self.minimum_damage_rows),
            "minimum_damage_basis": (
                "relative_full_k4_lifts"
                if self.minimum_damage_authorizes_synthesis
                else "incompatible_middle_support_diagnostics"
            ),
            "source_changed_count_histogram": (
                self.source_changed_count_histogram
            ),
            "anchor_changed_count_histogram": (
                self.anchor_changed_count_histogram
            ),
            "k4_full_match_count_histogram": (
                self.k4_full_match_count_histogram
            ),
            "source_fixed_count": sum(
                not row.source_changed_columns for row in self.rows
            ),
            "anchor_fixed_count": sum(
                not row.anchor_changed_columns for row in self.rows
            ),
            "boundary_fixed_count": sum(row.boundary_fixed
                                          for row in self.rows),
            "defect_trace_fixed_count": sum(row.defect_trace_fixed
                                              for row in self.rows),
            "repair_fixed_count": sum(row.repair_fixed
                                        for row in self.rows),
            "all_target_preserving": all(row.target_preserved
                                           for row in self.rows),
            "all_defect_traces_covariant": all(
                row.defect_trace_covariant for row in self.rows
            ),
            "all_repair_equations_replayed": all(
                row.repair_equation_replayed for row in self.rows
            ),
            "middle_support_switch_authorizes_coordinate_action": False,
            "operational_action_promoted": bool(self.full_port_lifts),
            "H_root_composition_run": bool(self.full_k4_switch_rows),
            "H_root_composition_disposition": (
                "eligible_full_k4_switches_present"
                if self.full_k4_switch_rows
                else "skipped_no_full_signed_k4_switch"
            ),
            "evident_negative_control": (
                self.evident_negative_control.to_data()
            ),
            "minimum_damage_rows": [row.to_data()
                                    for row in self.minimum_damage_rows],
            "rows": ([row.to_data(include_literals=True) for row in self.rows]
                     if include_rows else []),
            "census_id": self.census_id,
        }
        data["report_sha256"] = stable_digest(data)
        return data


def _transform_sparse(
    entries: SparseEntries, cell_signs: Sequence[int],
) -> SparseEntries:
    return tuple((cell, coefficient * cell_signs[cell])
                 for cell, coefficient in entries)


@lru_cache(maxsize=32_768)
def _transform_witness_by_maps(
    witness: TermWitness,
    factor_sign_maps: tuple[
        tuple[int, ...], tuple[int, ...], tuple[int, ...]
    ],
) -> TermWitness:
    factors = tuple(
        tuple(coefficient * sign
              for coefficient, sign in zip(factor, signs, strict=True))
        for factor, signs in zip(
            witness.factors, factor_sign_maps, strict=True,
        )
    )
    image = witness_from_rank_one(
        witness.column,
        RankOneTerm(MatrixFormat(3, 3, 3).tensor_space(Z), factors),
    )
    cell_signs = tuple(
        factor_sign_maps[0][ia]
        * factor_sign_maps[1][ib]
        * factor_sign_maps[2][ic]
        for ia in range(9) for ib in range(9) for ic in range(9)
    )
    _require(
        image.entries == _transform_sparse(witness.entries, cell_signs),
        "factor and 729-cell diagonal actions disagree",
    )
    return image


def transform_witness(
    witness: TermWitness, action: DiagonalSandwichAction,
) -> TermWitness:
    """Apply one raw diagonal sandwich to a complete factor witness."""

    _require(type(witness) is TermWitness
             and type(action) is DiagonalSandwichAction,
             "diagonal witness transport needs strict operands")
    return _transform_witness_by_maps(witness, action.factor_sign_maps)


def _middle_edge_sign(witness: TermWitness, vertices: tuple[int, int]) -> int:
    middle = witness.factors[1]
    left, right = vertices
    _require(
        middle[left] in {-1, 1} and middle[right] in {-1, 1}
        and all(value == 0 for index, value in enumerate(middle)
                if index not in vertices),
        "K4 middle factor is not one signed two-vertex edge",
    )
    # Dividing by the leading sign equals multiplication over +/-1.
    return middle[left] * middle[right]


def _flat_witnesses(
    k4: SignedK4Context, label: str,
) -> tuple[TermWitness, ...]:
    sector = next(row for row in k4.flat_sectors
                  if row.pinned_label == label)
    signs = dict(sector.edge_signs)
    return tuple(
        next(witness for sign, witness in edge.signed_witnesses
             if sign == signs[edge.role])
        for edge in k4.edges
    )


def _same_class_sequence(
    left: Sequence[TermWitness], right: Sequence[TermWitness],
) -> bool:
    return tuple(witness_class(row) for row in left) == tuple(
        witness_class(row) for row in right
    )


def _source_owned_rows(bindings: NamedBindings) -> tuple[
    tuple[TermWitness, tuple[str, ...], str], ...
]:
    tagged = tuple(getattr(bindings.source_state, "terms"))
    by_key = {row.term_key: row for row in tagged}
    rows = tuple(
        (witness, tuple(by_key[witness.term_key].owners),
         str(by_key[witness.term_key].origin))
        for witness in bindings.source_terms
    )
    _require(
        len(rows) == 25
        and all(owners == dict(bindings.source_owners)[witness.term_key]
                for witness, owners, _ in rows),
        "named source owners differ from its literal tagged state",
    )
    return rows


def _target_entries() -> SparseEntries:
    return flatten_tensor_entries(
        MatrixFormat(3, 3, 3).canonical_target_tensor(Z)
    )


def _action_row(
    action: DiagonalSandwichAction, bindings: NamedBindings,
    k4: SignedK4Context, source_rows: Sequence[
        tuple[TermWitness, tuple[str, ...], str]
    ], source_profile: DefectProfile,
) -> ActionRow:
    cell_signs = action.cell_signs
    target = _target_entries()
    target_preserved = _transform_sparse(target, cell_signs) == target

    k4_sources = tuple(
        witness for edge in k4.edges for _, witness in edge.signed_witnesses
    )
    k4_images = tuple(transform_witness(row, action) for row in k4_sources)
    registry = {
        witness_class(witness): witness
        for edge in k4.edges for _, witness in edge.signed_witnesses
    }
    matches = tuple(
        registry.get(witness_class(image)) for image in k4_images
    )
    match_ids = tuple(None if row is None else row.term_sha256
                      for row in matches)
    full_k4_bijection = (
        all(row is not None for row in matches)
        and len({witness_class(image) for image in k4_images}) == 12
    )
    switch_vertices = set(k4.pinned_sector_switch_vertices)
    desired_middle_switch = True
    cursor = 0
    for edge in k4.edges:
        toggles = ((edge.vertices[0] in switch_vertices)
                   != (edge.vertices[1] in switch_vertices))
        multiplier = -1 if toggles else 1
        for _, source in edge.signed_witnesses:
            image = k4_images[cursor]
            cursor += 1
            desired_middle_switch &= (
                _middle_edge_sign(image, edge.vertices)
                == multiplier * _middle_edge_sign(source, edge.vertices)
            )

    base = _flat_witnesses(k4, "base")
    alternate = _flat_witnesses(k4, "alternate")
    base_images = tuple(transform_witness(row, action) for row in base)
    alternate_images = tuple(transform_witness(row, action)
                             for row in alternate)
    maps_base_to_alternate = _same_class_sequence(base_images, alternate)
    maps_alternate_to_base = _same_class_sequence(alternate_images, base)

    source_images = tuple(
        OwnedTermImage(
            source, transform_witness(source, action), owners, origin,
        )
        for source, owners, origin in source_rows
    )
    changed_columns = tuple(sorted(
        row.source.column for row in source_images if row.changed
    ))
    k4_classes = set(registry)
    outside_changed = tuple(sorted(
        row.source.column for row in source_images
        if row.changed and witness_class(row.source) not in k4_classes
    ))
    anchor_columns = set(fixed_anchor().indices)
    anchor_changed = tuple(sorted(
        column for column in changed_columns if column in anchor_columns
    ))

    source_boundary = tuple(getattr(bindings.source_state, "boundary_entries"))
    boundary_image = _transform_sparse(source_boundary, cell_signs)
    boundary_fixed = boundary_image == source_boundary
    image_witnesses = tuple(row.image for row in source_images)
    image_profile = defect_profile(
        image_witnesses, boundary_entries=boundary_image,
    )
    defect_cell_sets_fixed = all(
        getattr(image_profile, name) == getattr(source_profile, name)
        for name in ("v_cells", "u_c_cells", "u0_cells", "u1_cells")
    )
    defect_trace_covariant = (
        image_profile.incidence_multiplicities
        == source_profile.incidence_multiplicities
        and image_profile.flexible_multiplicities
        == source_profile.flexible_multiplicities
        and image_profile.nonlinear_residuals == tuple(
            value * cell_signs[cell]
            for cell, value in enumerate(source_profile.nonlinear_residuals)
        )
    )
    defect_trace_fixed = (
        image_profile.incidence_multiplicities
        == source_profile.incidence_multiplicities
        and image_profile.flexible_multiplicities
        == source_profile.flexible_multiplicities
        and image_profile.nonlinear_residuals
        == source_profile.nonlinear_residuals
    )

    repair = bindings.repair_direction
    repair_required = tuple(transform_witness(row, action)
                            for row in repair.required_terms)
    repair_produced = tuple(transform_witness(row, action)
                            for row in repair.produced_terms)
    repair_equation_replayed = term_sum(repair_required) == term_sum(
        repair_produced
    )
    repair_fixed = (
        _class_side(repair_required) == _class_side(repair.required_terms)
        and _class_side(repair_produced) == _class_side(repair.produced_terms)
    )
    source_fixed = not changed_columns
    anchor_fixed = not anchor_changed
    port_context_fixed = (
        source_fixed and anchor_fixed and boundary_fixed
        and defect_trace_fixed and repair_fixed
    )
    full_k4_switch = (
        full_k4_bijection and maps_base_to_alternate
        and maps_alternate_to_base
    )
    classification = (
        "full_port_stabilizer" if full_k4_switch and port_context_fixed
        else "relative_lift" if full_k4_switch
        else "incompatible"
    )
    provisional = {
        "schema": "plan22_diagonal_action_row_v1",
        "action_id": action.action_id,
        "target_preserved": target_preserved,
        "desired_middle_switch": desired_middle_switch,
        "k4_image_witness_ids": [row.term_sha256 for row in k4_images],
        "k4_image_match_ids": list(match_ids),
        "full_k4_bijection": full_k4_bijection,
        "maps_base_to_alternate": maps_base_to_alternate,
        "maps_alternate_to_base": maps_alternate_to_base,
        "source_image_witness_ids": [row.image.term_sha256
                                      for row in source_images],
        "source_owners": [list(row.owners) for row in source_images],
        "source_origins": [row.origin for row in source_images],
        "source_changed_columns": list(changed_columns),
        "outside_k4_changed_columns": list(outside_changed),
        "anchor_changed_columns": list(anchor_changed),
        "boundary_image": _sparse_data(boundary_image),
        "boundary_fixed": boundary_fixed,
        "image_profile_id": _profile_digest(image_profile),
        "defect_cell_sets_fixed": defect_cell_sets_fixed,
        "defect_trace_covariant": defect_trace_covariant,
        "defect_trace_fixed": defect_trace_fixed,
        "repair_required_image_ids": [row.term_sha256
                                       for row in repair_required],
        "repair_produced_image_ids": [row.term_sha256
                                       for row in repair_produced],
        "repair_equation_replayed": repair_equation_replayed,
        "repair_fixed": repair_fixed,
        "port_context_fixed": port_context_fixed,
        "classification": classification,
    }
    return ActionRow(
        action, target_preserved, desired_middle_switch, k4_images,
        match_ids, full_k4_bijection, maps_base_to_alternate,
        maps_alternate_to_base, source_images, changed_columns,
        outside_changed, anchor_changed, boundary_image, boundary_fixed,
        image_profile, defect_cell_sets_fixed, defect_trace_covariant,
        defect_trace_fixed, repair_required, repair_produced,
        repair_equation_replayed, repair_fixed, port_context_fixed,
        classification, stable_digest(provisional),
    )


@lru_cache(maxsize=1)
def compile_action_census() -> ActionCensus:
    """Exhaust the complete 512-action diagonal sign family."""

    bindings = compile_named_bindings()
    k4 = compile_next_context_steering().signed_k4_context
    source_rows = _source_owned_rows(bindings)
    source_profile = defect_profile(
        tuple(row[0] for row in source_rows),
        boundary_entries=tuple(getattr(bindings.source_state,
                                       "boundary_entries")),
    )
    compact = getattr(bindings.source_state, "defect")
    _require(
        all(getattr(source_profile, name) == tuple(getattr(compact, name))
            for name in ("v_cells", "u_c_cells", "u0_cells", "u1_cells")),
        "named source defect did not replay before the action census",
    )

    raw_actions = []
    for ordinal, signs in enumerate(product((-1, 1), repeat=9)):
        raw_actions.append(DiagonalSandwichAction.create(
            ordinal,
            tuple(signs[0:3]),  # type: ignore[arg-type]
            tuple(signs[3:6]),  # type: ignore[arg-type]
            tuple(signs[6:9]),  # type: ignore[arg-type]
        ))
    rows = tuple(
        _action_row(action, bindings, k4, source_rows, source_profile)
        for action in raw_actions
    )
    desired = tuple(row for row in rows if row.desired_middle_switch)
    full_k4 = tuple(row for row in rows if row.full_k4_switch)
    full_port = tuple(row for row in rows if row.full_port_lift)
    relative = tuple(row for row in rows
                     if row.classification == "relative_lift")
    port = tuple(row for row in rows if row.port_context_fixed)
    damage_pool = relative or desired
    minimum_score = min((row.damage_score for row in damage_pool),
                        default=None)
    minimum = tuple(row for row in damage_pool
                    if row.damage_score == minimum_score)
    negative = next(
        row for row in rows
        if row.action.p_signs == (-1, 1, 1)
        and row.action.q_signs == (1, 1, 1)
        and row.action.r_signs == (-1, 1, 1)
    )
    factor_count = len({row.action.factor_map_id for row in rows})
    witness_count = len({row.action.tensor_action_id for row in rows})
    _require(
        factor_count == 256 and witness_count == 64
        and len(desired) == 128
        and not full_k4 and not full_port and not relative
        and len(port) == 16
        and len(minimum) == 16
        and all(
            row.source_changed_columns == (61_933,)
            and not row.outside_k4_changed_columns
            and not row.anchor_changed_columns
            and not row.boundary_fixed and not row.repair_fixed
            for row in minimum
        )
        and negative.source_changed_columns == (
            874, 8_606, 18_414, 22_684, 24_852,
            39_825, 60_780, 68_217, 73_338, 73_742,
        )
        and negative.anchor_changed_columns == (
            874, 8_606, 18_414, 22_684, 24_852, 39_825, 60_780,
        )
        and negative.desired_middle_switch
        and not negative.full_k4_switch,
        "measured diagonal switch obstruction changed",
    )
    payload = {
        "schema": "plan22_diagonal_action_census_v1",
        "raw_row_ids": [row.row_id for row in rows],
        "canonical_factor_map_count": factor_count,
        "canonical_witness_action_count": witness_count,
        "desired_middle_switch_row_ids": [row.row_id for row in desired],
        "full_k4_switch_row_ids": [row.row_id for row in full_k4],
        "full_port_lift_row_ids": [row.row_id for row in full_port],
        "relative_lift_row_ids": [row.row_id for row in relative],
        "port_stabilizer_row_ids": [row.row_id for row in port],
        "minimum_damage_row_ids": [row.row_id for row in minimum],
        "minimum_damage_authorizes_synthesis": bool(relative),
        "evident_negative_control_row_id": negative.row_id,
    }
    return ActionCensus(
        rows, factor_count, witness_count, desired, full_k4, full_port,
        relative, port, minimum, bool(relative), negative,
        stable_digest(payload),
    )


@lru_cache(maxsize=1)
def action_census_report() -> dict[str, object]:
    """Return the compact measured action report used by the coordinator."""

    return compile_action_census().to_data(include_rows=False)


__all__ = [
    "ActionCensus", "ActionRow", "DiagonalSandwichAction", "OwnedTermImage",
    "Plan22ActionError", "action_census_report", "compile_action_census",
    "transform_witness",
]
