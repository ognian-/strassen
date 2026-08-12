"""Exact seed-boundary-zero buffer compiler for Plan 10 Phase 1.

The canonical Plan-9 widened margin dictionary is partitioned, separately for
each anchored root and unmatched goal, into nonlinear choices touching zero or
exactly one of the root's six physical seed-boundary cells.  Individual-root
APIs return strict literal records.  The all-root audit uses the equivalent
compact representation: a frozen literal-dictionary digest plus one byte of
partition data per nonlinear incidence.  This keeps the 51-million-incidence
replay lossless without retaining all records in memory simultaneously.

No support search, coefficient search, or h=8 construction lives here.
"""

from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import dataclass
from functools import lru_cache
from itertools import combinations, product
from types import MappingProxyType
from typing import Iterable, Mapping

from u3_anchor import (
    AnchoredRoot,
    anchored_roots,
    base_corner_cells,
    independent_root_edge_keys,
    residual_goals,
    verify_anchored_root,
)
from u3_branch import stable_digest
from u3_compiler import ColumnRecord, compile_columns
from u3_margin_core import (
    CURVATURE,
    NONLINEAR_PROFILES,
    project_root_domains,
    widened_margin_domains,
)
from u3_symmetry import goal_cells


PROFILE_ORDER = ("122", "212", "221", "222")
EXPECTED_ZERO_INCIDENCES = 51_215_128
EXPECTED_ZERO_PROFILE_TOTALS = {
    "122": 5_797_148,
    "212": 5_797_148,
    "221": 5_797_148,
    "222": 33_823_684,
}
EXPECTED_ZERO_WIDTH_RANGE = (6_424, 6_904)
EXPECTED_ONE_PORT_INCIDENCES = 1_517_550
EXPECTED_NONLINEAR_INCIDENCES = 52_732_678
EXPECTED_ONE_PROFILE_TOTALS = {
    "122": 46_994,
    "212": 46_994,
    "221": 46_994,
    "222": 1_376_568,
}

# Filled only from the two-route all-root replay.  They deliberately bind the
# literal dictionary separately from its root-local zero/one partitions.
EXPECTED_LITERAL_DICTIONARY_SHA256 = (
    "1a859490e03710e4da83f42fa52939155985b831f4389eb4e0e92dccfad61089"
)
EXPECTED_ALL_ROOT_CATALOG_SHA256 = (
    "3148644a84c52bc96faebee34b5ac8813ae228e1e898d918f457633084bcbd3a"
)


class BufferCompilerError(ValueError):
    """A literal buffer, root partition, or independent replay failed."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise BufferCompilerError(message)


def _bits(cells: Iterable[int]) -> int:
    value = 0
    for cell in cells:
        value |= 1 << cell
    return value


def _mask_cells(mask: int) -> tuple[int, ...]:
    output = []
    while mask:
        bit = mask & -mask
        output.append(bit.bit_length() - 1)
        mask ^= bit
    return tuple(output)


def _profile_tuple(counter: Counter[str]) -> tuple[int, int, int, int]:
    return tuple(counter[profile] for profile in PROFILE_ORDER)  # type: ignore[return-value]


@dataclass(frozen=True, slots=True)
class _LiteralChoice:
    goal: int
    column: int
    profile: str
    expansion_mask: int
    junk_mask: int
    junk_cells: tuple[int, ...]
    preimage_columns: tuple[int, ...]
    curvature: int

    def __post_init__(self) -> None:
        _require(self.goal in residual_goals(), "literal goal is not exterior")
        _require(type(self.column) is int and 0 <= self.column < 91_125,
                 "literal column is malformed")
        _require(self.profile in NONLINEAR_PROFILES,
                 "buffer dictionary contains a flexible profile")
        _require(self.junk_cells == tuple(sorted(set(self.junk_cells)))
                 and self.junk_mask == _bits(self.junk_cells),
                 "literal junk cells and mask disagree")
        _require(self.expansion_mask == (1 << self.goal) ^ self.junk_mask,
                 "literal expansion is not pinned goal XOR junk")
        _require(len(self.junk_cells) == (7 if self.profile == "222" else 3),
                 "nonlinear literal has the wrong full junk size")
        _require(self.preimage_columns == tuple(sorted(set(self.preimage_columns)))
                 and self.column in self.preimage_columns,
                 "literal exact-mask preimage is lossy or malformed")
        _require(self.curvature == CURVATURE[self.profile],
                 "literal curvature differs from the profile table")

    def dictionary_data(self) -> list[object]:
        return [
            self.goal,
            self.column,
            self.profile,
            hex(self.expansion_mask),
            hex(self.junk_mask),
            list(self.junk_cells),
            list(self.preimage_columns),
            self.curvature,
            self.profile == "222",
        ]


def _validate_public_literal(
    *,
    root_ordinal: int,
    edge_ordinals: tuple[int, int, int],
    boundary_cells: tuple[int, ...],
    goal: int,
    layer: int,
    column: int,
    profile: str,
    expansion_mask: int,
    junk_mask: int,
    junk_cells: tuple[int, ...],
    mask_size: int,
    preimage_columns: tuple[int, ...],
    curvature: int,
    is_222: bool,
) -> None:
    _require(type(root_ordinal) is int and 0 <= root_ordinal < 7_633,
             "buffer root ordinal is malformed")
    _require(len(edge_ordinals) == 3
             and edge_ordinals == tuple(sorted(set(edge_ordinals))),
             "buffer root edge key is malformed")
    _require(len(boundary_cells) == 6
             and boundary_cells == tuple(sorted(set(boundary_cells))),
             "buffer boundary is not six canonical cells")
    _require(goal in residual_goals() and layer in (1, 2, 3),
             "buffer goal or layer is malformed")
    literal = _LiteralChoice(
        goal, column, profile, expansion_mask, junk_mask, junk_cells,
        preimage_columns, curvature,
    )
    _require(mask_size == len(literal.junk_cells)
             and is_222 == (profile == "222"),
             "buffer size/222 annotations disagree with the literal")


@dataclass(frozen=True, order=True, slots=True)
class SeedBoundaryZeroBuffer:
    """One concrete nonlinear choice disjoint from a root's six ports."""

    root_ordinal: int
    edge_ordinals: tuple[int, int, int]
    boundary_cells: tuple[int, ...]
    goal: int
    layer: int
    column: int
    profile: str
    expansion_mask: int
    junk_mask: int
    junk_cells: tuple[int, ...]
    mask_size: int
    preimage_columns: tuple[int, ...]
    curvature: int
    is_222: bool

    def __post_init__(self) -> None:
        _validate_public_literal(**{
            field: getattr(self, field) for field in (
                "root_ordinal", "edge_ordinals", "boundary_cells", "goal",
                "layer", "column", "profile", "expansion_mask", "junk_mask",
                "junk_cells", "mask_size", "preimage_columns", "curvature",
                "is_222",
            )
        })
        _require(not (self.junk_mask & _bits(self.boundary_cells)),
                 "a zero-port buffer touches the seed boundary")

    def to_data(self) -> list[object]:
        return [
            self.column, self.profile, hex(self.expansion_mask),
            hex(self.junk_mask), list(self.junk_cells), self.mask_size,
            list(self.preimage_columns), self.curvature, self.is_222,
        ]


@dataclass(frozen=True, order=True, slots=True)
class SeedBoundaryOneChoice:
    """One concrete nonlinear choice touching exactly one physical port."""

    root_ordinal: int
    edge_ordinals: tuple[int, int, int]
    boundary_cells: tuple[int, ...]
    goal: int
    layer: int
    column: int
    profile: str
    expansion_mask: int
    junk_mask: int
    junk_cells: tuple[int, ...]
    mask_size: int
    preimage_columns: tuple[int, ...]
    curvature: int
    is_222: bool
    boundary_cell: int

    def __post_init__(self) -> None:
        _validate_public_literal(**{
            field: getattr(self, field) for field in (
                "root_ordinal", "edge_ordinals", "boundary_cells", "goal",
                "layer", "column", "profile", "expansion_mask", "junk_mask",
                "junk_cells", "mask_size", "preimage_columns", "curvature",
                "is_222",
            )
        })
        overlap = self.junk_mask & _bits(self.boundary_cells)
        _require(self.boundary_cell in self.boundary_cells
                 and overlap == 1 << self.boundary_cell,
                 "a one-port choice does not touch exactly its declared port")

    def to_data(self) -> list[object]:
        return [
            self.column, self.profile, hex(self.expansion_mask),
            hex(self.junk_mask), list(self.junk_cells), self.mask_size,
            list(self.preimage_columns), self.curvature, self.is_222,
            self.boundary_cell,
        ]


def _partition_sha256(
    goal: int,
    layer: int,
    boundary_cells: tuple[int, ...],
    column_codes: tuple[tuple[int, int], ...],
) -> str:
    """Bind canonical columns to 0=buffer or 1..6=physical port buckets."""

    _require(column_codes == tuple(sorted(column_codes))
             and all(0 <= code <= 6 for _, code in column_codes),
             "partition code row is noncanonical")
    return stable_digest({
        "schema": "plan10_seed_boundary_partition_v1",
        "goal": goal,
        "layer": layer,
        "boundary_cells": list(boundary_cells),
        # Hex is a compact, unambiguous one-byte encoding in canonical column
        # order.  The dictionary digest binds each position to its full mask.
        "columns": [column for column, _ in column_codes],
        "bucket_bytes": bytes(code for _, code in column_codes).hex(),
    })


@dataclass(frozen=True, slots=True)
class RootGoalBufferCatalog:
    """The complete zero/one nonlinear partition at one unmatched goal."""

    root_ordinal: int
    edge_ordinals: tuple[int, int, int]
    boundary_cells: tuple[int, ...]
    goal: int
    layer: int
    buffers: tuple[SeedBoundaryZeroBuffer, ...]
    one_port_choices: tuple[SeedBoundaryOneChoice, ...]
    literal_partition_sha256: str

    def __post_init__(self) -> None:
        _require(self.buffers == tuple(sorted(self.buffers,
                                               key=lambda item: item.column))
                 and self.one_port_choices == tuple(sorted(
                     self.one_port_choices, key=lambda item: item.column
                 )), "root-goal choices are not in canonical column order")
        all_choices = self.buffers + self.one_port_choices
        _require(bool(all_choices)
                 and len({item.column for item in all_choices}) == len(all_choices),
                 "root-goal nonlinear partition repeats or loses identity")
        for item in all_choices:
            _require((item.root_ordinal, item.edge_ordinals, item.boundary_cells,
                      item.goal, item.layer)
                     == (self.root_ordinal, self.edge_ordinals,
                         self.boundary_cells, self.goal, self.layer),
                     "root-goal catalog contains a foreign literal")
        port_ordinal = {cell: index + 1
                        for index, cell in enumerate(self.boundary_cells)}
        codes = tuple(sorted(
            [(item.column, 0) for item in self.buffers]
            + [(item.column, port_ordinal[item.boundary_cell])
               for item in self.one_port_choices]
        ))
        _require(self.literal_partition_sha256
                 == _partition_sha256(
                     self.goal, self.layer, self.boundary_cells, codes
                 ), "root-goal literal partition digest disagrees")

    @property
    def zero_count(self) -> int:
        return len(self.buffers)

    @property
    def one_count(self) -> int:
        return len(self.one_port_choices)

    @property
    def nonlinear_count(self) -> int:
        return self.zero_count + self.one_count

    @property
    def zero_profile_counts(self) -> Counter[str]:
        return Counter(item.profile for item in self.buffers)

    @property
    def one_profile_counts(self) -> Counter[str]:
        return Counter(item.profile for item in self.one_port_choices)

    def summary_data(self) -> list[object]:
        return [
            self.goal, self.layer, self.zero_count, self.one_count,
            list(_profile_tuple(self.zero_profile_counts)),
            list(_profile_tuple(self.one_profile_counts)),
            self.literal_partition_sha256,
        ]


def _root_digest(
    dictionary_sha256: str,
    root_ordinal: int,
    edge_ordinals: tuple[int, int, int],
    boundary_cells: tuple[int, ...],
    domain_rows: list[list[object]],
) -> str:
    return stable_digest({
        "schema": "plan10_root_buffer_catalog_v1",
        "literal_dictionary_sha256": dictionary_sha256,
        "root_ordinal": root_ordinal,
        "edge_ordinals": list(edge_ordinals),
        "boundary_cells": list(boundary_cells),
        "domains": domain_rows,
    })


@dataclass(frozen=True, slots=True)
class RootBufferCatalog:
    """All thirteen root-local goal catalogs with lossless literal records."""

    root_ordinal: int
    edge_ordinals: tuple[int, int, int]
    boundary_cells: tuple[int, ...]
    unmatched_goals: tuple[int, ...]
    domains: tuple[RootGoalBufferCatalog, ...]
    literal_dictionary_sha256: str
    literal_catalog_sha256: str

    def __post_init__(self) -> None:
        _require(len(self.domains) == len(self.unmatched_goals) == 13
                 and self.unmatched_goals == tuple(sorted(set(self.unmatched_goals)))
                 and tuple(item.goal for item in self.domains)
                 == self.unmatched_goals,
                 "root buffer catalog does not contain thirteen unmatched goals")
        _require(len(self.literal_dictionary_sha256) == 64,
                 "literal dictionary digest is malformed")
        for domain in self.domains:
            _require((domain.root_ordinal, domain.edge_ordinals,
                      domain.boundary_cells)
                     == (self.root_ordinal, self.edge_ordinals,
                         self.boundary_cells),
                     "root buffer catalog contains a foreign domain")
        expected = _root_digest(
            self.literal_dictionary_sha256, self.root_ordinal,
            self.edge_ordinals, self.boundary_cells,
            [domain.summary_data() for domain in self.domains],
        )
        _require(self.literal_catalog_sha256 == expected,
                 "root literal catalog digest disagrees")

    @property
    def buffers(self) -> tuple[SeedBoundaryZeroBuffer, ...]:
        return tuple(buffer for domain in self.domains for buffer in domain.buffers)

    @property
    def one_port_choices(self) -> tuple[SeedBoundaryOneChoice, ...]:
        return tuple(choice for domain in self.domains
                     for choice in domain.one_port_choices)

    @property
    def zero_count(self) -> int:
        return sum(domain.zero_count for domain in self.domains)

    @property
    def one_count(self) -> int:
        return sum(domain.one_count for domain in self.domains)

    def compatible_buffers(
        self, used_nonlinear_goals: Iterable[int]
    ) -> tuple[SeedBoundaryZeroBuffer, ...]:
        """Return concrete buffers whose pinned goal is not already in a core."""

        used = frozenset(used_nonlinear_goals)
        _require(used <= frozenset(self.unmatched_goals),
                 "core goal set contains a goal foreign to this root")
        return tuple(buffer for domain in self.domains
                     if domain.goal not in used for buffer in domain.buffers)

    def compatible_buffer_count(self, used_nonlinear_goals: Iterable[int]) -> int:
        used = frozenset(used_nonlinear_goals)
        _require(used <= frozenset(self.unmatched_goals),
                 "core goal set contains a goal foreign to this root")
        return sum(domain.zero_count for domain in self.domains
                   if domain.goal not in used)


def _preimages_from_domains() -> Mapping[int, Mapping[int, tuple[int, ...]]]:
    return MappingProxyType({
        goal: MappingProxyType({item.junk_mask: item.columns
                                for item in domain.mask_preimages})
        for goal, domain in widened_margin_domains().items()
    })


@lru_cache(maxsize=1)
def _primary_literals() -> Mapping[int, tuple[_LiteralChoice, ...]]:
    records = compile_columns()
    preimages = _preimages_from_domains()
    output = {}
    for goal, domain in widened_margin_domains().items():
        rows = tuple(_LiteralChoice(
            goal,
            choice.column,
            choice.profile,
            records[choice.column].expansion_mask,
            choice.junk_mask,
            choice.junk_cells,
            preimages[goal][choice.junk_mask],
            choice.curvature,
        ) for choice in domain.nonlinear_choices)
        _require(tuple(row.column for row in rows)
                 == tuple(sorted({row.column for row in rows})),
                 "primary nonlinear dictionary is noncanonical")
        output[goal] = rows
    _require(sum(map(len, output.values())) == 10_138,
             "primary nonlinear dictionary width changed")
    return MappingProxyType(output)


@lru_cache(maxsize=1)
def _independent_literals() -> Mapping[int, tuple[_LiteralChoice, ...]]:
    """Rebuild nonlinear margin literals directly from raw compiled columns."""

    corner = _bits(base_corner_cells())
    grouped: dict[int, list[ColumnRecord]] = {
        goal: [] for goal in residual_goals()
    }
    all_fibers: dict[int, dict[int, list[int]]] = {
        goal: defaultdict(list) for goal in residual_goals()
    }
    for record in compile_columns():
        if (record.goal_bucket == 1
                and record.goal_pins[0] in grouped
                and not (record.expansion_mask & corner)):
            goal = record.goal_pins[0]
            junk_mask = _bits(record.junk_cells)
            all_fibers[goal][junk_mask].append(record.index)
            if record.profile in NONLINEAR_PROFILES:
                grouped[goal].append(record)
    output = {}
    for goal in residual_goals():
        rows = []
        for record in sorted(grouped[goal], key=lambda item: item.index):
            junk_mask = _bits(record.junk_cells)
            rows.append(_LiteralChoice(
                goal, record.index, record.profile, record.expansion_mask,
                junk_mask, record.junk_cells,
                tuple(sorted(all_fibers[goal][junk_mask])),
                record.local_rectangle_codimension,
            ))
        output[goal] = tuple(rows)
    _require(sum(map(len, output.values())) == 10_138,
             "independent nonlinear dictionary width changed")
    return MappingProxyType(output)


def _dictionary_digest(
    literals: Mapping[int, tuple[_LiteralChoice, ...]]
) -> str:
    return stable_digest({
        "schema": "plan10_literal_nonlinear_buffer_dictionary_v1",
        "rows": [[goal, [row.dictionary_data() for row in literals[goal]]]
                 for goal in residual_goals()],
    })


@lru_cache(maxsize=1)
def literal_buffer_dictionary_report() -> dict[str, object]:
    """Freeze and independently replay every reusable nonlinear literal."""

    primary = _primary_literals()
    independent = _independent_literals()
    primary_digest = _dictionary_digest(primary)
    independent_digest = _dictionary_digest(independent)
    _require(primary == independent and primary_digest == independent_digest,
             "independent literal dictionary differs from Plan-9 widening")
    if EXPECTED_LITERAL_DICTIONARY_SHA256:
        _require(primary_digest == EXPECTED_LITERAL_DICTIONARY_SHA256,
                 "literal nonlinear dictionary digest changed")
    profiles = Counter(row.profile for rows in primary.values() for row in rows)
    sizes = Counter(len(row.junk_cells) for rows in primary.values() for row in rows)
    preimages = Counter(len(row.preimage_columns)
                        for rows in primary.values() for row in rows)
    return {
        "kind": "plan10_literal_buffer_dictionary",
        "goal_count": len(primary),
        "nonlinear_choice_count": sum(map(len, primary.values())),
        "profile_inventory": dict(sorted(profiles.items())),
        "junk_size_inventory": dict(sorted(sizes.items())),
        "preimage_multiplicity_histogram": dict(sorted(preimages.items())),
        "literal_dictionary_sha256": primary_digest,
        "independent_dictionary_sha256": independent_digest,
        "independent_equal": True,
    }


def _literal_to_buffer(
    literal: _LiteralChoice,
    root_ordinal: int,
    edge_ordinals: tuple[int, int, int],
    boundary_cells: tuple[int, ...],
    layer: int,
) -> SeedBoundaryZeroBuffer:
    return SeedBoundaryZeroBuffer(
        root_ordinal, edge_ordinals, boundary_cells, literal.goal, layer,
        literal.column, literal.profile, literal.expansion_mask,
        literal.junk_mask, literal.junk_cells, len(literal.junk_cells),
        literal.preimage_columns, literal.curvature,
        literal.profile == "222",
    )


def _literal_to_one(
    literal: _LiteralChoice,
    root_ordinal: int,
    edge_ordinals: tuple[int, int, int],
    boundary_cells: tuple[int, ...],
    layer: int,
    boundary_cell: int,
) -> SeedBoundaryOneChoice:
    return SeedBoundaryOneChoice(
        root_ordinal, edge_ordinals, boundary_cells, literal.goal, layer,
        literal.column, literal.profile, literal.expansion_mask,
        literal.junk_mask, literal.junk_cells, len(literal.junk_cells),
        literal.preimage_columns, literal.curvature,
        literal.profile == "222", boundary_cell,
    )


def _typed_catalog(
    root_ordinal: int,
    edge_ordinals: tuple[int, int, int],
    boundary_cells: tuple[int, ...],
    unmatched_goals: tuple[int, ...],
    literals: Mapping[int, tuple[_LiteralChoice, ...]],
    dictionary_sha256: str,
    *,
    check_plan9_projection: AnchoredRoot | None,
) -> RootBufferCatalog:
    boundary_mask = _bits(boundary_cells)
    port_ordinal = {cell: index + 1
                    for index, cell in enumerate(boundary_cells)}
    projections = ({item.goal: item for item in project_root_domains(
        check_plan9_projection
    )} if check_plan9_projection is not None else None)
    domains = []
    for goal in unmatched_goals:
        layer = sum(value == 2 for value in _goal_coordinate(goal))
        buffers = []
        one = []
        codes = []
        for literal in literals[goal]:
            overlap = literal.junk_mask & boundary_mask
            _require(overlap.bit_count() <= 1,
                     "a nonlinear margin literal touches several root ports")
            if not overlap:
                buffers.append(_literal_to_buffer(
                    literal, root_ordinal, edge_ordinals, boundary_cells, layer
                ))
                code = 0
            else:
                cell = (overlap & -overlap).bit_length() - 1
                one.append(_literal_to_one(
                    literal, root_ordinal, edge_ordinals, boundary_cells,
                    layer, cell,
                ))
                code = port_ordinal[cell]
            codes.append((literal.column, code))
        partition = _partition_sha256(
            goal, layer, boundary_cells, tuple(codes)
        )
        domain = RootGoalBufferCatalog(
            root_ordinal, edge_ordinals, boundary_cells, goal, layer,
            tuple(buffers), tuple(one), partition,
        )
        if projections is not None:
            projected = projections[goal]
            _require(projected.zero_counts
                     == (domain.zero_profile_counts.total()
                         - domain.zero_profile_counts["222"],
                         domain.zero_profile_counts["222"]),
                     "typed zero bucket differs from Plan-9 projection")
            for index, cell in enumerate(boundary_cells):
                counts = Counter(item.profile for item in one
                                 if item.boundary_cell == cell)
                _require(projected.port_counts[index]
                         == (counts.total() - counts["222"], counts["222"]),
                         "typed one-port bucket differs from Plan-9 projection")
        domains.append(domain)
    rows = [domain.summary_data() for domain in domains]
    digest = _root_digest(dictionary_sha256, root_ordinal, edge_ordinals,
                          boundary_cells, rows)
    return RootBufferCatalog(
        root_ordinal, edge_ordinals, boundary_cells, unmatched_goals,
        tuple(domains), dictionary_sha256, digest,
    )


@lru_cache(maxsize=None)
def _goal_coordinate(goal: int) -> tuple[int, int, int]:
    coordinate = dict(zip(goal_cells(), product(range(3), repeat=3)))
    _require(goal in coordinate, "goal is not a matrix-multiplication cell")
    return coordinate[goal]


def _canonical_root(root_or_ordinal: AnchoredRoot | int) -> AnchoredRoot:
    if type(root_or_ordinal) is int:
        _require(0 <= root_or_ordinal < 7_633, "root ordinal is outside J.1m7")
        return anchored_roots()[root_or_ordinal]
    _require(type(root_or_ordinal) is AnchoredRoot,
             "buffer compiler needs a root ordinal or AnchoredRoot")
    root = verify_anchored_root(root_or_ordinal)
    _require(anchored_roots()[root.ordinal] == root,
             "root ordinal is not canonical")
    return root


@lru_cache(maxsize=32)
def _root_buffer_catalog(root_ordinal: int) -> RootBufferCatalog:
    root = anchored_roots()[root_ordinal]
    boundary_cells = _mask_cells(root.boundary_mask)
    dictionary_sha256 = literal_buffer_dictionary_report()[
        "literal_dictionary_sha256"
    ]
    return _typed_catalog(
        root.ordinal, root.edge_ordinals, boundary_cells,
        root.unmatched_goals, _primary_literals(), str(dictionary_sha256),
        check_plan9_projection=root,
    )


def root_buffer_catalog(root_or_ordinal: AnchoredRoot | int) -> RootBufferCatalog:
    """Compile a strict literal zero/one catalog for one canonical root."""

    return _root_buffer_catalog(_canonical_root(root_or_ordinal).ordinal)


@lru_cache(maxsize=1)
def _independent_root_descriptors() -> tuple[
    tuple[tuple[int, int, int], tuple[int, ...], tuple[int, ...]], ...
]:
    """Build roots via six chosen vertices/perfect pairings and raw seeds."""

    records = compile_columns()
    coordinates = dict(zip(goal_cells(), product(range(3), repeat=3)))
    by_pair: dict[tuple[int, int], list[ColumnRecord]] = defaultdict(list)
    for record in records:
        if record.goal_bucket == 2:
            by_pair[record.goal_pins].append(record)  # type: ignore[index]
    edge_data = {}
    for ordinal, pair in enumerate(combinations(residual_goals(), 2)):
        distance = sum(coordinates[pair[0]][axis]
                       != coordinates[pair[1]][axis] for axis in range(3))
        if distance != 1:
            continue
        low = tuple(record for record in by_pair[pair]
                    if record.local_rectangle_codimension == 1)
        _require(len(low) == 1, "independent low edge is not unique")
        edge_data[ordinal] = (pair, low[0])
    _require(len(edge_data) == 45, "independent low-edge table changed")
    output = []
    for key in independent_root_edge_keys():
        matched = {goal for ordinal in key for goal in edge_data[ordinal][0]}
        unmatched = tuple(goal for goal in residual_goals() if goal not in matched)
        boundary = 0
        for ordinal in key:
            boundary ^= _bits(edge_data[ordinal][1].junk_cells)
        cells = _mask_cells(boundary)
        _require(len(cells) == 6, "independent root lost its six-cell boundary")
        output.append((key, cells, unmatched))
    _require(len(output) == 7_633, "independent root descriptor count changed")
    return tuple(output)


@lru_cache(maxsize=32)
def independent_root_buffer_catalog(root_ordinal: int) -> RootBufferCatalog:
    """Rebuild one typed catalog without consuming an AnchoredRoot mask/domain."""

    _require(type(root_ordinal) is int and 0 <= root_ordinal < 7_633,
             "independent root ordinal is outside J.1m7")
    key, boundary_cells, unmatched = _independent_root_descriptors()[root_ordinal]
    dictionary_sha256 = _dictionary_digest(_independent_literals())
    return _typed_catalog(
        root_ordinal, key, boundary_cells, unmatched,
        _independent_literals(), dictionary_sha256,
        check_plan9_projection=None,
    )


def _compact_root_row(
    root_ordinal: int,
    edge_ordinals: tuple[int, int, int],
    boundary_cells: tuple[int, ...],
    unmatched_goals: tuple[int, ...],
    literals: Mapping[int, tuple[_LiteralChoice, ...]],
    dictionary_sha256: str,
) -> tuple[
    list[object], Counter[str], Counter[str], Counter[int], int, int,
]:
    """Rebuild one catalog without allocating its public literal records."""

    boundary_mask = _bits(boundary_cells)
    port_ordinal = {cell: index + 1
                    for index, cell in enumerate(boundary_cells)}
    zero_profiles: Counter[str] = Counter()
    one_profiles: Counter[str] = Counter()
    preimages: Counter[int] = Counter()
    domain_rows = []
    zero_total = 0
    one_total = 0
    for goal in unmatched_goals:
        layer = sum(value == 2 for value in _goal_coordinate(goal))
        zero = Counter()
        one = Counter()
        codes = []
        for literal in literals[goal]:
            overlap = literal.junk_mask & boundary_mask
            _require(overlap.bit_count() <= 1,
                     "compact nonlinear partition found a multiport choice")
            if overlap:
                cell = (overlap & -overlap).bit_length() - 1
                code = port_ordinal[cell]
                one[literal.profile] += 1
                one_profiles[literal.profile] += 1
                one_total += 1
            else:
                code = 0
                zero[literal.profile] += 1
                zero_profiles[literal.profile] += 1
                preimages[len(literal.preimage_columns)] += 1
                zero_total += 1
            codes.append((literal.column, code))
        partition = _partition_sha256(goal, layer, boundary_cells, tuple(codes))
        domain_rows.append([
            goal, layer, zero.total(), one.total(),
            list(_profile_tuple(zero)), list(_profile_tuple(one)), partition,
        ])
    root_sha = _root_digest(dictionary_sha256, root_ordinal, edge_ordinals,
                            boundary_cells, domain_rows)
    row = [
        root_ordinal, list(edge_ordinals), list(boundary_cells),
        list(unmatched_goals), zero_total, one_total, domain_rows, root_sha,
    ]
    return row, zero_profiles, one_profiles, preimages, zero_total, one_total


def _all_root_route(*, independent: bool) -> dict[str, object]:
    literals = _independent_literals() if independent else _primary_literals()
    dictionary_sha256 = _dictionary_digest(literals)
    roots = (_independent_root_descriptors() if independent else tuple(
        (root.edge_ordinals, _mask_cells(root.boundary_mask), root.unmatched_goals)
        for root in anchored_roots()
    ))
    rows = []
    zero_profiles: Counter[str] = Counter()
    one_profiles: Counter[str] = Counter()
    preimages: Counter[int] = Counter()
    zero_widths = []
    one_total = 0
    for ordinal, (key, boundary_cells, unmatched) in enumerate(roots):
        row, zero, one, fibers, zero_width, one_width = _compact_root_row(
            ordinal, key, boundary_cells, unmatched, literals,
            dictionary_sha256,
        )
        rows.append(row)
        zero_profiles.update(zero)
        one_profiles.update(one)
        preimages.update(fibers)
        zero_widths.append(zero_width)
        one_total += one_width
    catalog_sha256 = stable_digest({
        "schema": "plan10_all_root_buffer_catalog_v1",
        "literal_dictionary_sha256": dictionary_sha256,
        "roots": rows,
    })
    return {
        "root_count": len(rows),
        "root_goal_count": sum(len(row[6]) for row in rows),
        "zero_incidences": sum(zero_widths),
        "one_port_incidences": one_total,
        "nonlinear_incidences": sum(zero_widths) + one_total,
        "zero_width_minimum": min(zero_widths),
        "zero_width_maximum": max(zero_widths),
        "zero_width_histogram": dict(sorted(Counter(zero_widths).items())),
        "zero_profile_totals": dict(sorted(zero_profiles.items())),
        "one_profile_totals": dict(sorted(one_profiles.items())),
        "zero_junk_size_totals": {
            3: sum(zero_profiles[profile] for profile in PROFILE_ORDER[:-1]),
            7: zero_profiles["222"],
        },
        "zero_preimage_multiplicity_histogram": dict(sorted(preimages.items())),
        "literal_dictionary_sha256": dictionary_sha256,
        "literal_catalog_sha256": catalog_sha256,
    }


@lru_cache(maxsize=1)
def all_root_buffer_report() -> dict[str, object]:
    """Compile and independently replay all 7,633 buffer catalogs."""

    primary = _all_root_route(independent=False)
    independent = _all_root_route(independent=True)
    _require(primary == independent,
             "independent all-root buffer catalogs differ from the producer")
    _require(primary["root_count"] == 7_633
             and primary["root_goal_count"] == 99_229,
             "all-root buffer coverage changed")
    _require(primary["zero_incidences"] == EXPECTED_ZERO_INCIDENCES
             and primary["zero_profile_totals"]
             == EXPECTED_ZERO_PROFILE_TOTALS,
             "all-root zero-buffer workload targets changed")
    _require((primary["zero_width_minimum"], primary["zero_width_maximum"])
             == EXPECTED_ZERO_WIDTH_RANGE,
             "per-root zero-buffer width range changed")
    _require(primary["zero_incidences"] + primary["one_port_incidences"]
             == primary["nonlinear_incidences"],
             "all-root zero/one partition does not conserve nonlinear choices")
    _require(primary["one_port_incidences"] == EXPECTED_ONE_PORT_INCIDENCES
             and primary["nonlinear_incidences"]
             == EXPECTED_NONLINEAR_INCIDENCES
             and primary["one_profile_totals"] == EXPECTED_ONE_PROFILE_TOTALS,
             "all-root one-port or conserved nonlinear incidence count changed")
    if EXPECTED_ALL_ROOT_CATALOG_SHA256:
        _require(primary["literal_catalog_sha256"]
                 == EXPECTED_ALL_ROOT_CATALOG_SHA256,
                 "all-root literal buffer catalog digest changed")
    return {
        "kind": "plan10_all_root_seed_boundary_zero_buffers",
        **primary,
        "independent_catalog_sha256": independent["literal_catalog_sha256"],
        "independent_equal": True,
        "partition_semantics": {
            "zero": "junk mask is disjoint from the six seed-boundary cells",
            "one": "junk mask meets exactly one physical seed-boundary cell",
            "multiport": 0,
        },
    }


phase1_buffer_report = all_root_buffer_report


__all__ = [
    "BufferCompilerError",
    "EXPECTED_ALL_ROOT_CATALOG_SHA256",
    "EXPECTED_LITERAL_DICTIONARY_SHA256",
    "EXPECTED_NONLINEAR_INCIDENCES",
    "EXPECTED_ONE_PORT_INCIDENCES",
    "EXPECTED_ONE_PROFILE_TOTALS",
    "EXPECTED_ZERO_INCIDENCES",
    "EXPECTED_ZERO_PROFILE_TOTALS",
    "EXPECTED_ZERO_WIDTH_RANGE",
    "PROFILE_ORDER",
    "RootBufferCatalog",
    "RootGoalBufferCatalog",
    "SeedBoundaryOneChoice",
    "SeedBoundaryZeroBuffer",
    "all_root_buffer_report",
    "independent_root_buffer_catalog",
    "literal_buffer_dictionary_report",
    "phase1_buffer_report",
    "root_buffer_catalog",
]
