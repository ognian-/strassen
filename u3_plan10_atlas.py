"""Strict near-core atlas and non-blocking teacher for Plan 10.

The atlas preserves the five levels declared by ``plan-10.md``.  In
particular, a low six-core is not called a buffer alignment, a support word,
or a molecule.  Entries are built only after replaying their canonical core
ordinal.  The block-26 presentation is a checked comparison fingerprint and
never enters the active search or a pruning premise.
"""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from functools import lru_cache
from typing import Iterable, Mapping, Sequence

from plan6_fixtures import block26_u3_fixture
from u3_anchor import anchored_roots, fixed_anchor
from u3_branch import stable_digest
from u3_compiler import compile_columns, raw_dictionary
from u3_core_coefficients import (
    CoefficientProbeResult,
    CoreCoefficientError,
    CoreCoefficientProblem,
    affine_separator_gate,
    all_one_gate,
    bounded_rational_probe,
    finite_sign_gate,
    verify_coefficient_problem,
)
from u3_deficit_atlas import (
    decompose_relative_presentations,
    reference_residual_terms,
)
from u3_j1m6 import J1M6Core, core_at
from u3_j1m7 import (
    J1M7BufferJoin,
    J1M7Problem,
    J1M7SolveResult,
    problem_from_root,
    replay_support_witness,
)
from u3_j1m7_buffers import root_buffer_catalog
from u3_flexible_lift import verify_flexible_lift
from u3_symmetry import apply_word, word_stabilizer


ATLAS_LEVELS = (
    "six_core_low_band",
    "buffer_aligned",
    "flex_capacity",
    "support",
    "algorithmic",
)
COEFFICIENT_OUTCOMES = ("positive", "negative", "unknown")
COEFFICIENT_ROUTES = frozenset((
    "all_one", "finite_sign", "rational_probe", "affine_separator",
    "not_attempted",
))


class Plan10AtlasError(ValueError):
    """A near-core entry, level promotion, or teacher claim is malformed."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise Plan10AtlasError(message)


def _is_digest(value: object) -> bool:
    return (
        type(value) is str
        and len(value) == 64
        and all(character in "0123456789abcdef" for character in value)
    )


def _mask_cells(mask: int) -> tuple[int, ...]:
    output = []
    value = mask
    while value:
        bit = value & -value
        output.append(bit.bit_length() - 1)
        value ^= bit
    return tuple(output)


def _overlap_components(
    columns: tuple[int, ...], masks: tuple[int, ...],
) -> tuple[tuple[int, ...], ...]:
    remaining = set(range(len(columns)))
    output = []
    while remaining:
        start = min(remaining)
        component = {start}
        frontier = [start]
        remaining.remove(start)
        while frontier:
            left = frontier.pop()
            neighbours = tuple(
                right for right in remaining if masks[left] & masks[right]
            )
            for right in neighbours:
                remaining.remove(right)
                component.add(right)
                frontier.append(right)
        output.append(tuple(sorted(columns[index] for index in component)))
    return tuple(sorted(output))


def _min_fill_width(masks: tuple[int, ...]) -> int:
    adjacency = {
        left: {right for right in range(len(masks))
               if right != left and masks[left] & masks[right]}
        for left in range(len(masks))
    }
    width = 0
    while adjacency:
        def score(vertex: int) -> tuple[int, int, int]:
            neighbours = adjacency[vertex]
            missing = sum(
                right not in adjacency[left]
                for position, left in enumerate(sorted(neighbours))
                for right in sorted(neighbours)[position + 1:]
            )
            return missing, len(neighbours), vertex

        vertex = min(adjacency, key=score)
        neighbours = tuple(adjacency[vertex])
        width = max(width, len(neighbours))
        for position, left in enumerate(neighbours):
            for right in neighbours[position + 1:]:
                adjacency[left].add(right)
                adjacency[right].add(left)
        for neighbour in neighbours:
            adjacency[neighbour].discard(vertex)
        del adjacency[vertex]
    return width


def _interaction_fingerprint(
    columns: tuple[int, ...], masks: tuple[int, ...],
) -> tuple[tuple[tuple[int, ...], ...], int]:
    """Return the literal term-overlap components and min-fill width."""

    _require(
        len(columns) == len(masks)
        and len(columns) == len(set(columns))
        and all(type(column) is int and 0 <= column < 91_125
                for column in columns)
        and all(type(mask) is int and mask >= 0 for mask in masks),
        "interaction fingerprint received malformed literal terms",
    )
    return _overlap_components(columns, masks), _min_fill_width(masks)


@lru_cache(maxsize=1)
def _anchor_support_group():
    group = word_stabilizer(fixed_anchor().indices)
    _require(len(group) == 12,
             "fixed-anchor support stabilizer changed from order twelve")
    return group


@lru_cache(maxsize=32)
def _root_buffer_lookup(root_ordinal: int):
    catalog = root_buffer_catalog(root_ordinal)
    lookup = {
        (buffer.goal, buffer.column): buffer
        for domain in catalog.domains for buffer in domain.buffers
    }
    _require(len(lookup) == sum(len(domain.buffers)
                                for domain in catalog.domains),
             "root buffer catalog repeats a goal/column literal")
    return lookup


@dataclass(frozen=True, slots=True)
class SixCoreLowBandEntry:
    """One replayed residual-8/10/12 six-core, before any buffer claim."""

    root_ordinal: int
    root_sha256: str
    edge_ordinals: tuple[int, int, int]
    root_seed_stabilizer_order: int
    core_ordinal: int
    core_sha256: str
    columns: tuple[int, ...]
    goals: tuple[int, ...]
    profiles: tuple[str, ...]
    off_port_masks: tuple[int, ...]
    residual_mask: int
    residual_weight: int
    overlap_components: tuple[tuple[int, ...], ...]
    interaction_width: int

    def __post_init__(self) -> None:
        _require(type(self.root_ordinal) is int
                 and 0 <= self.root_ordinal < 7_633,
                 "atlas root ordinal is out of range")
        problem = problem_from_root(self.root_ordinal)
        root = anchored_roots()[self.root_ordinal]
        _require(self.root_sha256 == root.root_sha256
                 and self.edge_ordinals == root.edge_ordinals,
                 "atlas entry belongs to another literal root")
        rebuilt = core_at(problem.core_problem, self.core_ordinal)
        _require(rebuilt.core_sha256 == self.core_sha256
                 and rebuilt.columns == self.columns
                 and rebuilt.goals == self.goals
                 and tuple(choice.profile for choice in rebuilt.choices)
                 == self.profiles
                 and tuple(choice.off_port_mask for choice in rebuilt.choices)
                 == self.off_port_masks
                 and rebuilt.rho_mask == self.residual_mask
                 and self.residual_weight == self.residual_mask.bit_count()
                 and self.residual_weight in (8, 10, 12),
                 "atlas low-band entry differs from canonical core replay")
        _require(self.overlap_components
                 == _overlap_components(self.columns, self.off_port_masks)
                 and self.interaction_width
                 == _min_fill_width(self.off_port_masks),
                 "atlas component or width annotation changed")
        stabilizer = sum(
            apply_word(symmetry, root.seed_indices)
            == tuple(sorted(root.seed_indices))
            for symmetry in _anchor_support_group()
        )
        _require(self.root_seed_stabilizer_order == stabilizer >= 1,
                 "atlas root stabilizer context changed")

    @classmethod
    def from_core(
        cls, problem: J1M7Problem, core: J1M6Core,
    ) -> "SixCoreLowBandEntry":
        _require(type(problem) is J1M7Problem and type(core) is J1M6Core,
                 "low-band atlas compiler needs a typed problem/core")
        root = anchored_roots()[problem.root_ordinal]
        masks = tuple(choice.off_port_mask for choice in core.choices)
        group = _anchor_support_group()
        stabilizer = sum(
            apply_word(symmetry, root.seed_indices)
            == tuple(sorted(root.seed_indices)) for symmetry in group
        )
        return cls(
            root.ordinal,
            root.root_sha256,
            root.edge_ordinals,
            stabilizer,
            core.ordinal,
            core.core_sha256,
            core.columns,
            core.goals,
            tuple(choice.profile for choice in core.choices),
            masks,
            core.rho_mask,
            core.rho_mask.bit_count(),
            _overlap_components(core.columns, masks),
            _min_fill_width(masks),
        )

    def to_data(self) -> dict[str, object]:
        return {
            "root_ordinal": self.root_ordinal,
            "root_sha256": self.root_sha256,
            "edge_ordinals": list(self.edge_ordinals),
            "anchor_support_stabilizer_order": 12,
            "root_seed_stabilizer_order": self.root_seed_stabilizer_order,
            "core_ordinal": self.core_ordinal,
            "core_sha256": self.core_sha256,
            "columns": list(self.columns),
            "goals": list(self.goals),
            "profiles": list(self.profiles),
            "off_port_cells": [list(_mask_cells(mask))
                               for mask in self.off_port_masks],
            "residual_cells": list(_mask_cells(self.residual_mask)),
            "residual_weight": self.residual_weight,
            "overlap_components": [list(row)
                                   for row in self.overlap_components],
            "interaction_width": self.interaction_width,
            "literal_validation_precedes_canonicalization": True,
        }


@dataclass(frozen=True, slots=True)
class BufferAlignedEntry:
    """One literal aligned pair; still not a molecule or support by default."""

    root_ordinal: int
    core_ordinal: int
    core_sha256: str
    buffer_column: int
    buffer_goal: int
    buffer_profile: str
    buffer_mask: int
    buffer_preimages: tuple[int, ...]
    overlap: int
    cancellation_gain: int
    buffered_residual_mask: int
    pre_buffer_components: tuple[tuple[int, ...], ...]
    pre_buffer_interaction_width: int
    post_buffer_components: tuple[tuple[int, ...], ...]
    post_buffer_interaction_width: int
    remaining_flexible_goals: tuple[int, ...]
    matching_capacity: bool
    exact_solution_count: int
    witness_sha256: str | None

    @classmethod
    def from_join(cls, root_ordinal: int, join: J1M7BufferJoin):
        _require(type(join) is J1M7BufferJoin,
                 "buffer atlas compiler needs a literal joined pair")
        return cls(
            root_ordinal,
            join.core.ordinal,
            join.core.core_sha256,
            join.buffer.column,
            join.buffer.goal,
            join.buffer.profile,
            join.buffer.junk_mask,
            join.buffer.preimage_columns,
            join.overlap,
            join.cancellation_gain,
            join.buffered_residual_mask,
            *_interaction_fingerprint(
                join.core.columns,
                tuple(choice.off_port_mask for choice in join.core.choices),
            ),
            *_interaction_fingerprint(
                join.core.columns + (join.buffer.column,),
                tuple(choice.off_port_mask for choice in join.core.choices)
                + (join.buffer.junk_mask,),
            ),
            join.flexible.domain_goals,
            join.matching_capacity_survivor,
            join.flexible.solution_count,
            None if join.witness is None else join.witness.witness_sha256,
        )

    def __post_init__(self) -> None:
        _require(type(self.root_ordinal) is int
                 and 0 <= self.root_ordinal < 7_633
                 and type(self.core_ordinal) is int
                 and self.core_ordinal >= 0
                 and 0 <= self.buffer_column < 91_125
                 and 0 <= self.buffer_goal < 729,
                 "buffer-aligned atlas identity is malformed")
        problem = problem_from_root(self.root_ordinal)
        core = core_at(problem.core_problem, self.core_ordinal)
        _require(core.core_sha256 == self.core_sha256,
                 "buffer-aligned atlas core changed under ordinal replay")
        buffer = _root_buffer_lookup(self.root_ordinal).get(
            (self.buffer_goal, self.buffer_column)
        )
        _require(buffer is not None,
                 "buffer-aligned literal is absent from its root catalog")
        assert buffer is not None
        record = compile_columns()[self.buffer_column]
        _require(record.goal_pins == (self.buffer_goal,)
                 and record.profile == self.buffer_profile == buffer.profile
                 and self.buffer_mask == buffer.junk_mask
                 and self.buffer_preimages == buffer.preimage_columns
                 and self.buffer_mask.bit_count() in (3, 7)
                 and self.buffer_column in self.buffer_preimages
                 and self.buffer_goal not in core.goals,
                 "buffer-aligned atlas literal changed")
        expected_residual = core.rho_mask ^ self.buffer_mask
        expected_overlap = (core.rho_mask & self.buffer_mask).bit_count()
        expected_gain = core.rho_mask.bit_count() - expected_residual.bit_count()
        expected_goals = tuple(
            domain.goal for domain in problem.core_problem.flexible_domains
            if domain.goal not in set(core.goals) | {self.buffer_goal}
        )
        core_masks = tuple(choice.off_port_mask for choice in core.choices)
        expected_pre = _interaction_fingerprint(core.columns, core_masks)
        expected_post = _interaction_fingerprint(
            core.columns + (self.buffer_column,),
            core_masks + (self.buffer_mask,),
        )
        _require(self.overlap == expected_overlap
                 and self.cancellation_gain == expected_gain
                 and self.buffered_residual_mask == expected_residual
                 and self.buffered_residual_mask.bit_count() in (1, 3, 5)
                 and self.pre_buffer_components == expected_pre[0]
                 and self.pre_buffer_interaction_width == expected_pre[1]
                 and self.post_buffer_components == expected_post[0]
                 and self.post_buffer_interaction_width == expected_post[1]
                 and self.remaining_flexible_goals == expected_goals
                 and len(self.remaining_flexible_goals) == 6
                 and len(set(self.remaining_flexible_goals)) == 6
                 and (self.exact_solution_count > 0) == self.matching_capacity
                 and (self.witness_sha256 is not None)
                 == (self.exact_solution_count > 0),
                 "buffer-aligned atlas gate statuses disagree")

    def to_data(self) -> dict[str, object]:
        return {
            "root_ordinal": self.root_ordinal,
            "core_ordinal": self.core_ordinal,
            "core_sha256": self.core_sha256,
            "buffer_column": self.buffer_column,
            "buffer_goal": self.buffer_goal,
            "buffer_profile": self.buffer_profile,
            "buffer_cells": list(_mask_cells(self.buffer_mask)),
            "buffer_preimages": list(self.buffer_preimages),
            "overlap": self.overlap,
            "cancellation_gain": self.cancellation_gain,
            "buffered_residual_cells": list(_mask_cells(
                self.buffered_residual_mask
            )),
            "pre_buffer_components": [list(component)
                                      for component in self.pre_buffer_components],
            "pre_buffer_interaction_width": self.pre_buffer_interaction_width,
            "post_buffer_components": [list(component)
                                       for component in self.post_buffer_components],
            "post_buffer_interaction_width": self.post_buffer_interaction_width,
            "remaining_flexible_goals": list(self.remaining_flexible_goals),
            "matching_capacity": self.matching_capacity,
            "exact_solution_count": self.exact_solution_count,
            "witness_sha256": self.witness_sha256,
            "molecule_claimed": False,
        }


@dataclass(frozen=True, slots=True)
class SupportCoefficientStatus:
    """A three-valued coefficient result bound to one replayed support word."""

    witness_sha256: str
    support_word_sha256: str
    outcome: str
    route: str
    reason: str | None
    lift_sha256: str | None
    equations_verified: int
    assignments_tested: int

    def __post_init__(self) -> None:
        _require(_is_digest(self.witness_sha256)
                 and _is_digest(self.support_word_sha256)
                 and self.outcome in COEFFICIENT_OUTCOMES
                 and self.route in COEFFICIENT_ROUTES
                 and type(self.equations_verified) is int
                 and type(self.assignments_tested) is int
                 and self.assignments_tested >= 0,
                 "support coefficient status is malformed")
        if self.outcome == "positive":
            _require(self.route in {"all_one", "finite_sign", "rational_probe"}
                     and self.reason is None
                     and _is_digest(self.lift_sha256)
                     and self.equations_verified == 729,
                     "positive support status lacks a verified 729 lift")
        elif self.outcome == "negative":
            _require(self.route == "affine_separator"
                     and type(self.reason) is str and bool(self.reason)
                     and self.lift_sha256 is None
                     and self.equations_verified == 0,
                     "negative support status is not an exact affine exit")
        else:
            _require(type(self.reason) is str and bool(self.reason)
                     and self.lift_sha256 is None
                     and self.equations_verified == 0,
                     "unknown support status needs a scoped reason")

    @classmethod
    def from_probe(
        cls,
        witness_sha256: str,
        word_columns: tuple[int, ...],
        binding: tuple[CoreCoefficientProblem, CoefficientProbeResult] | None,
    ) -> "SupportCoefficientStatus":
        _require(_is_digest(witness_sha256)
                 and word_columns == tuple(sorted(set(word_columns)))
                 and len(word_columns) == 23,
                 "coefficient status needs one canonical support word")
        word_sha256 = stable_digest({
            "schema": "plan10_support_word_v1",
            "columns": list(word_columns),
        })
        if binding is None:
            return cls(
                witness_sha256,
                word_sha256,
                "unknown",
                "not_attempted",
                "coefficient_routes_not_attempted_for_this_support_witness",
                None,
                0,
                0,
            )
        _require(
            type(binding) is tuple
            and len(binding) == 2
            and type(binding[0]) is CoreCoefficientProblem
            and type(binding[1]) is CoefficientProbeResult,
            "support coefficient result lacks its typed coefficient problem",
        )
        problem, probe = binding
        _require(
            problem.word == word_columns,
            "coefficient probe is bound to another support word",
        )
        _require(
            problem.support_verified
            and problem.completion_partition == (7, 6),
            "support coefficient probe needs a verified 7+6 problem",
        )
        try:
            verify_coefficient_problem(problem)
            if probe.route == "affine_separator":
                replayed = affine_separator_gate(problem)
            elif probe.route == "all_one":
                replayed = all_one_gate(problem)
            elif probe.route == "finite_sign":
                replayed = finite_sign_gate(problem)
            else:
                _require(
                    probe.route == "rational_probe"
                    and probe.assignments_tested > 0,
                    "rational probe lacks a replayable assignment bound",
                )
                replayed = bounded_rational_probe(
                    problem, maximum_assignments=probe.assignments_tested,
                )
        except CoreCoefficientError as exc:
            raise Plan10AtlasError(
                "coefficient problem or route failed literal replay"
            ) from exc
        _require(replayed == probe,
                 "stored coefficient probe differs from exact route replay")
        lift_sha256 = None
        equations_verified = 0
        if probe.outcome == "positive":
            _require(probe.lift is not None
                     and probe.lift.indices == word_columns,
                     "positive lift is attached to another support word")
            # This replays supports, occurrence values, and every rational
            # Brent coordinate; the integer annotation alone is not trusted.
            lift = verify_flexible_lift(
                probe.lift, requested_indices=word_columns
            )
            lift_sha256 = lift.lift_sha256
            equations_verified = lift.equations_verified
        return cls(
            witness_sha256,
            word_sha256,
            probe.outcome,
            probe.route,
            probe.reason,
            lift_sha256,
            equations_verified,
            probe.assignments_tested,
        )

    def to_data(self) -> dict[str, object]:
        return {
            "outcome": self.outcome,
            "route": self.route,
            "reason": self.reason,
            "support_word_sha256": self.support_word_sha256,
            "lift_sha256": self.lift_sha256,
            "equations_verified": self.equations_verified,
            "assignments_tested": self.assignments_tested,
            "bound_to_support_witness": self.witness_sha256,
        }


@dataclass(frozen=True, slots=True)
class SupportAtlasEntry:
    """One literal GF(2) support and its explicitly scoped coefficient state."""

    root_ordinal: int
    join: J1M7BufferJoin
    coefficient: SupportCoefficientStatus

    def __post_init__(self) -> None:
        _require(type(self.root_ordinal) is int
                 and 0 <= self.root_ordinal < 7_633
                 and type(self.join) is J1M7BufferJoin
                 and self.join.witness is not None
                 and type(self.coefficient) is SupportCoefficientStatus,
                 "support atlas entry is malformed")
        problem = problem_from_root(self.root_ordinal)
        witness = self.join.witness
        _require(witness is not None
                 and witness.core.root_ordinal == self.root_ordinal
                 and replay_support_witness(problem, witness)
                 and self.coefficient.witness_sha256
                 == witness.witness_sha256,
                 "support atlas entry failed its literal witness replay")
        word = tuple(sorted(witness.word_columns))
        _require(self.coefficient.support_word_sha256 == stable_digest({
            "schema": "plan10_support_word_v1", "columns": list(word),
        }), "coefficient status is bound to another support word")

    @property
    def witness_sha256(self) -> str:
        witness = self.join.witness
        _require(witness is not None, "support atlas entry lost its witness")
        return witness.witness_sha256

    def to_data(self) -> dict[str, object]:
        witness = self.join.witness
        _require(witness is not None, "support atlas entry lost its witness")
        return {
            "root_ordinal": self.root_ordinal,
            "core_ordinal": self.join.core.ordinal,
            "core_sha256": self.join.core.core_sha256,
            "join_sha256": self.join.join_sha256,
            "witness_sha256": witness.witness_sha256,
            "word_columns": list(sorted(witness.word_columns)),
            "word_weight": len(witness.word_columns),
            "support_status": "verified_gf2_729",
            "coefficient_status": self.coefficient.to_data(),
        }


@lru_cache(maxsize=1)
def teacher_report() -> dict[str, object]:
    """Replay the singleton block-26 reference without activating it."""

    fixture = block26_u3_fixture()
    records = compile_columns()
    _, _, target, _ = raw_dictionary()
    expansion = 0
    for column in fixture.indices:
        expansion ^= records[column].expansion_mask
    _require(expansion == target and len(fixture.indices) == 26,
             "block-26 teacher failed literal target replay")
    reference = reference_residual_terms()
    components = decompose_relative_presentations(
        {column: "flexible" for column in reference},
        candidate_terms=reference,
        cancel_common=False,
    )
    _require(len(reference) == len(components) == 19
             and all(component.support_zero and component.rational_zero
                     for component in components),
             "block-26 teacher self-comparison changed")
    reference_columns = tuple(sorted(reference))
    reference_masks = tuple(records[column].expansion_mask
                            for column in reference_columns)
    residual_mask = 0
    for mask in reference_masks:
        residual_mask ^= mask
    teacher_components, teacher_width = _interaction_fingerprint(
        reference_columns, reference_masks
    )
    _require(residual_mask.bit_count() == 19
             and tuple(map(len, teacher_components)) == (1,) * 19
             and teacher_width == 0,
             "block-26 singleton teacher fingerprint changed")
    return {
        "availability": "verified_singleton_block26",
        "word_weight": 26,
        "fixed_anchor_terms": 7,
        "residual_singleton_terms": 19,
        "relative_self_components": 19,
        "fingerprint": {
            "residual_weight": residual_mask.bit_count(),
            "overlap": None,
            "component_sizes": [len(component)
                                for component in teacher_components],
            "interaction_width": teacher_width,
            "buffer_signature": None,
        },
        "full_729_target_replay": True,
        "active_search_term": False,
        "used_for_pruning": False,
        "j1m7_witness_claimed": False,
        "sheared_or_genuine_block_product_claimed": False,
        "molecule_inferred": False,
        "generation_inferred": False,
    }


def teacher_active_comparison(
    low_entries: Sequence[SixCoreLowBandEntry],
    aligned_entries: Sequence[BufferAlignedEntry],
) -> dict[str, object]:
    """Compare fingerprints without importing the teacher into the search."""

    lows = tuple(low_entries)
    aligned = tuple(aligned_entries)
    _require(all(type(entry) is SixCoreLowBandEntry for entry in lows)
             and all(type(entry) is BufferAlignedEntry for entry in aligned),
             "teacher comparison received untyped active atlas entries")
    teacher = teacher_report()
    fingerprint = teacher["fingerprint"]
    _require(type(fingerprint) is dict,
             "teacher fingerprint is not a literal record")
    residual_weight = int(fingerprint["residual_weight"])
    component_sizes = tuple(int(value)
                            for value in fingerprint["component_sizes"])
    width = int(fingerprint["interaction_width"])

    low_residual_matches = sum(
        entry.residual_weight == residual_weight for entry in lows
    )
    low_component_matches = sum(
        tuple(sorted(map(len, entry.overlap_components))) == component_sizes
        for entry in lows
    )
    low_width_matches = sum(entry.interaction_width == width for entry in lows)
    low_complete_matches = sum(
        entry.residual_weight == residual_weight
        and tuple(sorted(map(len, entry.overlap_components))) == component_sizes
        and entry.interaction_width == width
        for entry in lows
    )
    residual_histogram = Counter(entry.residual_weight for entry in lows)
    pre_component_histogram = Counter(
        tuple(sorted(map(len, entry.pre_buffer_components)))
        for entry in aligned
    )
    post_component_histogram = Counter(
        tuple(sorted(map(len, entry.post_buffer_components)))
        for entry in aligned
    )
    buffer_histogram = Counter(
        (entry.buffer_profile, entry.buffer_mask.bit_count(), entry.overlap,
         entry.cancellation_gain, entry.buffered_residual_mask.bit_count())
        for entry in aligned
    )
    return {
        "status": "compared" if lows or aligned else "unavailable_no_active_entries",
        "teacher_kind": "singleton_block26_residual",
        "active_low_band_count": len(lows),
        "active_buffer_aligned_count": len(aligned),
        "active_residual_weight_histogram": {
            str(key): value for key, value in sorted(residual_histogram.items())
        },
        "active_pre_buffer_component_size_histogram": {
            "+".join(map(str, key)): value
            for key, value in sorted(pre_component_histogram.items())
        },
        "active_post_buffer_component_size_histogram": {
            "+".join(map(str, key)): value
            for key, value in sorted(post_component_histogram.items())
        },
        "active_buffer_signature_histogram": {
            ":".join(map(str, key)): value
            for key, value in sorted(buffer_histogram.items())
        },
        "field_match_counts": {
            "residual_weight": low_residual_matches,
            "pre_buffer_component_sizes": low_component_matches,
            "pre_buffer_interaction_width": low_width_matches,
            "complete_comparable_low_fingerprint": low_complete_matches,
        },
        "overlap_comparison": "unavailable_teacher_has_no_buffer",
        "buffer_signature_comparison": "unavailable_teacher_has_no_buffer",
        "post_buffer_comparison": "unavailable_teacher_has_no_buffer",
        "active_search_term": False,
        "used_for_pruning": False,
        "molecule_inferred": False,
        "generation_inferred": False,
        "known_algorithm_in_active_family_inferred": False,
    }


def build_atlas(
    results: Sequence[J1M7SolveResult],
    *,
    coefficient_results: Mapping[
        str, tuple[CoreCoefficientProblem, CoefficientProbeResult]
    ] | None = None,
    algorithmic_witness_ids: Iterable[str] = (),
) -> dict[str, object]:
    """Build a literal five-level atlas from exact or prefix results."""

    typed = tuple(results)
    _require(typed and all(type(result) is J1M7SolveResult for result in typed),
             "Plan-10 atlas needs typed support results")
    _require(len({result.problem_sha256 for result in typed}) == len(typed),
             "Plan-10 atlas repeats a root problem")
    algorithmic = tuple(sorted(set(algorithmic_witness_ids)))
    _require(all(_is_digest(item) for item in algorithmic),
             "algorithmic atlas IDs are malformed")
    probes = {} if coefficient_results is None else dict(coefficient_results)
    _require(all(
        _is_digest(key)
        and type(value) is tuple
        and len(value) == 2
        and type(value[0]) is CoreCoefficientProblem
        and type(value[1]) is CoefficientProbeResult
        for key, value in probes.items()
    ),
             "support coefficient-result map is malformed")

    low_entries = []
    aligned_entries = []
    for result in typed:
        root_ordinal = result.root_ordinal
        problem = problem_from_root(root_ordinal)
        _require(problem.problem_sha256 == result.problem_sha256,
                 "atlas result is attached to another literal root")
        low_entries.extend(
            SixCoreLowBandEntry.from_core(problem, core)
            for core in result.near_cores
        )
        aligned_entries.extend(
            BufferAlignedEntry.from_join(root_ordinal, join)
            for join in result.buffer_joins
        )
    lows = tuple(low_entries)
    aligned = tuple(aligned_entries)
    capacity = tuple(entry for entry in aligned if entry.matching_capacity)
    support_joins = tuple(
        join
        for result in typed
        for join in result.buffer_joins
        if join.flexible.solution_count > 0
    )
    witness_ids = {
        join.witness.witness_sha256
        for join in support_joins if join.witness is not None
    }
    _require(len(witness_ids) == len(support_joins)
             and set(probes) <= witness_ids,
             "coefficient result is foreign to the retained support atlas")
    support_entries = []
    for join in support_joins:
        witness = join.witness
        _require(witness is not None,
                 "positive support join lost its literal witness")
        word = tuple(sorted(witness.word_columns))
        status = SupportCoefficientStatus.from_probe(
            witness.witness_sha256, word, probes.get(witness.witness_sha256)
        )
        support_entries.append(SupportAtlasEntry(
            witness.core.root_ordinal, join, status
        ))
    support = tuple(support_entries)
    support_by_id = {entry.witness_sha256: entry for entry in support}
    _require(set(algorithmic) <= set(support_by_id)
             and all(support_by_id[item].coefficient.outcome == "positive"
                     and support_by_id[item].coefficient.equations_verified == 729
                     and support_by_id[item].coefficient.lift_sha256 is not None
                     for item in algorithmic),
             "algorithmic promotion needs this support's verified positive "
             "729-equation lift")

    counts = {
        "six_core_low_band": len(lows),
        "buffer_aligned": len(aligned),
        "flex_capacity": len(capacity),
        "support": len(support),
        "algorithmic": len(algorithmic),
    }
    first_nonempty = next((level for level in ATLAS_LEVELS if counts[level]), None)
    first_empty_after_nonempty = None
    if first_nonempty is not None:
        start = ATLAS_LEVELS.index(first_nonempty)
        first_empty_after_nonempty = next(
            (level for level in ATLAS_LEVELS[start + 1:] if not counts[level]),
            None,
        )
    residual_histogram = Counter(entry.residual_weight for entry in lows)
    component_histogram = Counter(
        tuple(sorted(len(component) for component in entry.overlap_components))
        for entry in lows
    )
    payload = {
        "schema": "plan10_near_core_buffer_atlas_v3",
        "coverage": [{
            "problem_sha256": result.problem_sha256,
            "interval": [result.shard.start, result.end],
            "requested_stop": result.shard.stop,
            "completed": result.completed,
            "segment_sha256": result.segment_sha256,
        } for result in typed],
        "level_counts": counts,
        "first_nonempty_level": first_nonempty,
        "first_empty_level_after_nonempty": first_empty_after_nonempty,
        "residual_weight_histogram": dict(sorted(residual_histogram.items())),
        "component_size_histogram": {
            "+".join(map(str, key)): value
            for key, value in sorted(component_histogram.items())
        },
        "six_core_low_band_entries": [entry.to_data() for entry in lows],
        "buffer_aligned_entries": [entry.to_data() for entry in aligned],
        "support_entries": [entry.to_data() for entry in support],
        "support_coefficient_contract": list(COEFFICIENT_OUTCOMES),
        "support_coefficient_outcome_histogram": dict(sorted(Counter(
            entry.coefficient.outcome for entry in support
        ).items())),
        "algorithmic_witness_ids": list(algorithmic),
        "algorithmic_entries": [support_by_id[item].to_data()
                                for item in algorithmic],
        "teacher": {
            **teacher_report(),
            "active_comparison": teacher_active_comparison(lows, aligned),
        },
        "molecule_claimed": False,
        "recurrence_implies_generation": False,
    }
    return {
        "kind": "plan10_near_core_buffer_atlas",
        **payload,
        "atlas_sha256": stable_digest(payload),
    }


__all__ = [
    "ATLAS_LEVELS", "COEFFICIENT_OUTCOMES", "BufferAlignedEntry",
    "Plan10AtlasError",
    "SixCoreLowBandEntry", "SupportAtlasEntry",
    "SupportCoefficientStatus", "build_atlas", "teacher_active_comparison",
    "teacher_report",
]
