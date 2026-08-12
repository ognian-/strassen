"""Decorated fixed-anchor transport for Plan 11.

The root arrows themselves are the exact twelve-element fixed-anchor action
already verified by :mod:`u3_plan10_transport`.  Plan 11 adds two things:

* transport of complete aggregated six-core buckets, including a reranked
  literal target witness; and
* transport of the full ``C_R(U,rho) Z_R(V,q) F_R(W,s)`` decorated state.

Canonical six-core ordinal intervals are deliberately *not* transported:
the target action does not preserve the local option order.  Execution
counters are likewise work performed, not mathematical orbit data.  Complete
bucket multiplicities and complete decorated witnesses are transportable.
"""

from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache
from typing import Iterable

from u3_anchor import anchored_roots, fixed_anchor
from u3_branch import stable_digest
from u3_j1m6 import J1M6Core, J1M6Problem, problem_from_root, transversal_count
from u3_j1m7_buffers import SeedBoundaryZeroBuffer, root_buffer_catalog
from u3_plan10_transport import (
    EXPECTED_ORBIT_COUNT,
    EXPECTED_ORBIT_SIZE_HISTOGRAM,
    RootTransport,
    anchor_root_transports,
    root_transport_report,
    verify_root_transport,
)
from u3_plan11_core import Plan11CoreBucket
from u3_symmetry import apply_word, column_permutation


class Plan11TransportError(ValueError):
    """A decorated state or claimed Plan-11 transport is malformed."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise Plan11TransportError(message)


def _is_digest(value: object) -> bool:
    return (
        type(value) is str
        and len(value) == 64
        and all(character in "0123456789abcdef" for character in value)
    )


def _map_mask(mask: int, permutation: tuple[int, ...]) -> int:
    _require(type(mask) is int and mask >= 0, "transport mask is malformed")
    output = 0
    value = mask
    while value:
        bit = value & -value
        output |= 1 << permutation[bit.bit_length() - 1]
        value ^= bit
    return output


def _xor(masks: Iterable[int]) -> int:
    output = 0
    for mask in masks:
        output ^= mask
    return output


def _root_problem(root_ordinal: int) -> J1M6Problem:
    roots = anchored_roots()
    _require(
        type(root_ordinal) is int and 0 <= root_ordinal < len(roots),
        "decorated-state root ordinal lies outside the atlas",
    )
    return problem_from_root(roots[root_ordinal])


def _transport_endpoints(transport: RootTransport) -> tuple[J1M6Problem, J1M6Problem]:
    _require(type(transport) is RootTransport, "transport arrow is untyped")
    return (
        _root_problem(transport.representative_ordinal),
        _root_problem(transport.target_ordinal),
    )


def _choice_by_column(problem: J1M6Problem, column: int):
    matches = tuple(
        option
        for domain in problem.port_domains
        for option in domain.options
        if option.column == column
    )
    _require(len(matches) == 1, "mapped port column is absent or ambiguous")
    return matches[0]


@lru_cache(maxsize=256)
def _suffix_counter(problem_sha256: str, root_ordinal: int):
    problem = _root_problem(root_ordinal)
    _require(
        problem.problem_sha256 == problem_sha256,
        "core rank cache received a foreign problem digest",
    )
    goal_bit = {
        goal: 1 << ordinal
        for ordinal, goal in enumerate(problem.unmatched_goals)
    }

    @lru_cache(maxsize=None)
    def count(layer: int, used: int) -> int:
        if layer == len(problem.port_domains):
            return 1
        return sum(
            count(layer + 1, used | goal_bit[option.goal])
            for option in problem.port_domains[layer].options
            if not used & goal_bit[option.goal]
        )

    return goal_bit, count


def _rank_core(problem: J1M6Problem, choices: tuple[object, ...]) -> int:
    """Rank a literal six-port tuple in the existing canonical order."""

    _require(
        len(choices) == len(problem.port_domains) == 6,
        "core ranking needs one option per physical port",
    )
    goal_bit, suffix_count = _suffix_counter(
        problem.problem_sha256, problem.root_ordinal
    )
    rank = 0
    used = 0
    for layer, (domain, selected) in enumerate(zip(problem.port_domains, choices)):
        _require(selected in domain.options, "ranked option is absent from its port")
        found = False
        for option in domain.options:
            bit = goal_bit[option.goal]
            if used & bit:
                continue
            if option == selected:
                used |= bit
                found = True
                break
            rank += suffix_count(layer + 1, used | bit)
        _require(found, "ranked core repeats a used goal or changed option order")
    _require(rank < transversal_count(problem), "ranked core escaped its population")
    return rank


@dataclass(frozen=True, slots=True)
class TransportedCoreBucket:
    """The exact target image of one complete aggregated source bucket.

    ``mapped_witness_ordinal`` addresses the image of the source bucket's
    retained concrete tuple.  It need not be the target bucket's *first*
    ordinal, because canonical option ordering is not equivariant.
    """

    transport_id: str
    source_bucket_sha256: str
    source_root_ordinal: int
    target_problem_sha256: str
    target_root_ordinal: int
    used_goals: tuple[int, ...]
    rho_mask: int
    residual_weight: int
    nu_c: int
    profiles: tuple[str, ...]
    multiplicity: int
    mapped_witness_ordinal: int
    mapped_witness_columns: tuple[int, ...]
    mapped_witness_goals: tuple[int, ...]
    mapped_witness_core_sha256: str

    def __post_init__(self) -> None:
        _require(
            _is_digest(self.transport_id)
            and _is_digest(self.source_bucket_sha256)
            and _is_digest(self.target_problem_sha256)
            and _is_digest(self.mapped_witness_core_sha256),
            "transported bucket digest is malformed",
        )
        target = _root_problem(self.target_root_ordinal)
        _require(
            target.problem_sha256 == self.target_problem_sha256
            and type(self.source_root_ordinal) is int
            and self.source_root_ordinal >= 0,
            "transported bucket target identity is foreign",
        )
        _require(
            self.used_goals == tuple(sorted(set(self.used_goals)))
            and len(self.used_goals) == 6
            and set(self.used_goals) <= set(target.unmatched_goals),
            "transported bucket used goals are malformed",
        )
        _require(
            type(self.rho_mask) is int
            and self.rho_mask >= 0
            and self.residual_weight == self.rho_mask.bit_count()
            and len(self.profiles) == 6
            and self.nu_c == self.profiles.count("222")
            and type(self.multiplicity) is int
            and self.multiplicity > 0,
            "transported bucket grading is malformed",
        )
        _require(
            type(self.mapped_witness_ordinal) is int
            and 0 <= self.mapped_witness_ordinal < transversal_count(target)
            and len(self.mapped_witness_columns) == 6
            and len(set(self.mapped_witness_columns)) == 6
            and len(self.mapped_witness_goals) == 6
            and tuple(sorted(self.mapped_witness_goals)) == self.used_goals,
            "transported bucket witness address is malformed",
        )
        core = J1M6Core(
            target.problem_sha256,
            target.root_ordinal,
            self.mapped_witness_ordinal,
            tuple(_choice_by_column(target, column)
                  for column in self.mapped_witness_columns),
            self.rho_mask,
        )
        _require(
            core.goals == self.mapped_witness_goals
            and tuple(choice.profile for choice in core.choices) == self.profiles
            and core.nu_222 == self.nu_c
            and core.core_sha256 == self.mapped_witness_core_sha256
            and _rank_core(target, core.choices) == self.mapped_witness_ordinal,
            "transported bucket witness does not replay literally",
        )

    @property
    def target_key(self) -> tuple[object, ...]:
        return (
            self.target_root_ordinal,
            self.used_goals,
            self.rho_mask,
            self.residual_weight,
            self.nu_c,
            self.profiles,
        )

    def matches_complete_bucket(self, bucket: Plan11CoreBucket) -> bool:
        return (
            type(bucket) is Plan11CoreBucket
            and bucket.problem_sha256 == self.target_problem_sha256
            and bucket.key == self.target_key
            and bucket.multiplicity == self.multiplicity
        )

    def replay_witness(self) -> J1M6Core:
        target = _root_problem(self.target_root_ordinal)
        core = J1M6Core(
            target.problem_sha256,
            target.root_ordinal,
            self.mapped_witness_ordinal,
            tuple(_choice_by_column(target, column)
                  for column in self.mapped_witness_columns),
            self.rho_mask,
        )
        _require(
            _rank_core(target, core.choices) == self.mapped_witness_ordinal,
            "mapped witness ordinal changed on replay",
        )
        return core


def transport_core_bucket(
    transport: RootTransport,
    bucket: Plan11CoreBucket,
    *,
    source_interval: tuple[int, int],
) -> TransportedCoreBucket:
    """Map a complete-root bucket and rerank one concrete target witness.

    The explicit interval guard prevents a bucket accumulated on a partial
    canonical interval from being promoted to an orbit-wide multiplicity.
    """

    source, target = _transport_endpoints(transport)
    _require(
        type(source_interval) is tuple
        and source_interval == (0, transversal_count(source)),
        "partial core intervals are not transportable",
    )
    _require(
        type(bucket) is Plan11CoreBucket
        and bucket.root_ordinal == source.root_ordinal
        and bucket.problem_sha256 == source.problem_sha256,
        "core bucket belongs to neither the source root nor its problem",
    )
    source_core = bucket.replay_first(source)
    cells = transport.symmetry.cell_permutation()
    columns = column_permutation(transport.symmetry)
    mapped_rows = sorted(
        (
            cells[choice.port_cell],
            cells[choice.goal],
            columns[choice.column],
            transport.symmetry.profile_image(choice.profile),
        )
        for choice in source_core.choices
    )
    target_choices = tuple(
        _choice_by_column(target, column)
        for _, _, column, _ in mapped_rows
    )
    _require(
        tuple(choice.port_cell for choice in target_choices)
        == tuple(row[0] for row in mapped_rows)
        == target.ports
        and tuple(choice.goal for choice in target_choices)
        == tuple(row[1] for row in mapped_rows)
        and tuple(choice.profile for choice in target_choices)
        == tuple(row[3] for row in mapped_rows),
        "mapped source core disagrees with the target port dictionary",
    )
    rho = _map_mask(bucket.rho_mask, cells)
    ordinal = _rank_core(target, target_choices)
    core = J1M6Core(
        target.problem_sha256,
        target.root_ordinal,
        ordinal,
        target_choices,
        rho,
    )
    return TransportedCoreBucket(
        transport.transport_id,
        bucket.bucket_sha256,
        source.root_ordinal,
        target.problem_sha256,
        target.root_ordinal,
        tuple(sorted(cells[goal] for goal in bucket.used_goals)),
        rho,
        rho.bit_count(),
        bucket.nu_c,
        tuple(row[3] for row in mapped_rows),
        bucket.multiplicity,
        ordinal,
        core.columns,
        core.goals,
        core.core_sha256,
    )


@dataclass(frozen=True, slots=True)
class TransportedRootCounts:
    """Transport-safe complete-root mathematical populations only."""

    transport_id: str
    source_root_ordinal: int
    target_root_ordinal: int
    total_core_count: int
    mathematical_counts: tuple[tuple[str, int], ...]

    def __post_init__(self) -> None:
        _require(
            _is_digest(self.transport_id)
            and type(self.source_root_ordinal) is int
            and type(self.target_root_ordinal) is int
            and type(self.total_core_count) is int
            and self.total_core_count >= 0,
            "transported root-count identity is malformed",
        )
        _require(
            type(self.mathematical_counts) is tuple
            and self.mathematical_counts
            and tuple(name for name, _ in self.mathematical_counts)
            == tuple(sorted({name for name, _ in self.mathematical_counts}))
            and all(
                type(name) is str
                and bool(name)
                and type(value) is int
                and value >= 0
                for name, value in self.mathematical_counts
            ),
            "transported mathematical counts are empty or noncanonical",
        )


def transport_complete_root_counts(
    transport: RootTransport,
    mathematical_counts: Iterable[tuple[str, int]],
    *,
    source_interval: tuple[int, int],
    total_core_count: int,
    execution_counters: object = None,
) -> TransportedRootCounts:
    """Move complete-root populations, rejecting intervals and work metrics."""

    source, target = _transport_endpoints(transport)
    _require(
        type(total_core_count) is int
        and total_core_count == transversal_count(source)
        and type(source_interval) is tuple
        and source_interval == (0, total_core_count),
        "only a complete canonical root population is transportable",
    )
    _require(
        transversal_count(target) == total_core_count,
        "root transport changed the complete six-core population",
    )
    _require(
        execution_counters is None,
        "execution counters describe performed work and are not transportable",
    )
    rows = tuple(mathematical_counts)
    return TransportedRootCounts(
        transport.transport_id,
        transport.representative_ordinal,
        transport.target_ordinal,
        total_core_count,
        rows,
    )


@dataclass(frozen=True, slots=True)
class BufferTermState:
    """One goal-labelled literal zero-port term inside a decorated state."""

    goal: int
    column: int
    profile: str
    junk_mask: int
    preimage_columns: tuple[int, ...]

    def __post_init__(self) -> None:
        _require(
            type(self.goal) is int
            and self.goal >= 0
            and type(self.column) is int
            and self.column >= 0
            and type(self.profile) is str
            and self.profile
            and type(self.junk_mask) is int
            and self.junk_mask > 0
            and self.preimage_columns == tuple(sorted(set(self.preimage_columns)))
            and self.column in self.preimage_columns,
            "buffer-term state is malformed",
        )

    @classmethod
    def from_buffer(cls, buffer: SeedBoundaryZeroBuffer) -> "BufferTermState":
        _require(type(buffer) is SeedBoundaryZeroBuffer, "buffer term is untyped")
        return cls(
            buffer.goal,
            buffer.column,
            buffer.profile,
            buffer.junk_mask,
            buffer.preimage_columns,
        )


@dataclass(frozen=True, slots=True)
class DecoratedConvolutionState:
    """Minimal literal interface for a complete Plan-11 factor product.

    The state may be a near miss: ``rho ^ q`` need not equal ``s``.  The
    ``support_balanced`` property reports that final equation.  All factors,
    role partitions, multiplicities, and the canonical 23-column word are
    nevertheless checked against the live root dictionaries.
    """

    root_ordinal: int
    U: tuple[int, ...]
    V: tuple[int, ...]
    W: tuple[int, ...]
    rho_mask: int
    q_mask: int
    s_mask: int
    port_cells: tuple[int, ...]
    port_goals: tuple[int, ...]
    port_profiles: tuple[str, ...]
    port_columns: tuple[int, ...]
    buffers: tuple[BufferTermState, BufferTermState]
    flexible_columns: tuple[int, ...]
    core_multiplicity: int
    pair_multiplicity: int
    flexible_multiplicity: int
    word: tuple[int, ...]

    def __post_init__(self) -> None:
        problem = _root_problem(self.root_ordinal)
        _require(
            self.U == tuple(sorted(set(self.U)))
            and self.V == tuple(sorted(set(self.V)))
            and self.W == tuple(sorted(set(self.W)))
            and (len(self.U), len(self.V), len(self.W)) == (6, 2, 5)
            and set(self.U).isdisjoint(self.V)
            and set(self.U).isdisjoint(self.W)
            and set(self.V).isdisjoint(self.W)
            and set(self.U + self.V + self.W) == set(problem.unmatched_goals),
            "decorated U/V/W roles do not partition the thirteen goals",
        )
        _require(
            self.port_cells == problem.ports
            and len(self.port_goals) == len(self.port_profiles)
            == len(self.port_columns) == 6
            and tuple(sorted(self.port_goals)) == self.U,
            "decorated port roles are malformed",
        )
        port_choices = tuple(
            _choice_by_column(problem, column) for column in self.port_columns
        )
        _require(
            tuple(choice.port_cell for choice in port_choices) == self.port_cells
            and tuple(choice.goal for choice in port_choices) == self.port_goals
            and tuple(choice.profile for choice in port_choices)
            == self.port_profiles
            and self.rho_mask == _xor(
                choice.off_port_mask for choice in port_choices
            ),
            "decorated C factor differs from literal port choices",
        )
        _require(
            type(self.buffers) is tuple
            and len(self.buffers) == 2
            and all(type(item) is BufferTermState for item in self.buffers)
            and tuple((item.goal, item.column) for item in self.buffers)
            == tuple(sorted((item.goal, item.column) for item in self.buffers))
            and tuple(item.goal for item in self.buffers) == self.V,
            "decorated Z factor is not a canonical goal-labelled pair",
        )
        catalog = root_buffer_catalog(self.root_ordinal)
        by_column = {item.column: item for item in catalog.buffers}
        for item in self.buffers:
            literal = by_column.get(item.column)
            _require(
                literal is not None
                and item == BufferTermState.from_buffer(literal),
                "decorated buffer term differs from the root catalog",
            )
        _require(
            self.q_mask == _xor(item.junk_mask for item in self.buffers),
            "decorated buffer-pair XOR q is incorrect",
        )
        flexible_by_goal = {
            domain.goal: {option.column: option for option in domain.options}
            for domain in problem.flexible_domains
        }
        _require(
            type(self.flexible_columns) is tuple
            and len(self.flexible_columns) == 5,
            "decorated F factor needs five columns",
        )
        flexible_options = []
        for goal, column in zip(self.W, self.flexible_columns):
            option = flexible_by_goal[goal].get(column)
            _require(option is not None, "flexible column is absent from its W domain")
            flexible_options.append(option)
        _require(
            self.s_mask == _xor(option.junk_mask for option in flexible_options),
            "decorated flexible XOR s is incorrect",
        )
        _require(
            all(type(value) is int and value > 0 for value in (
                self.core_multiplicity,
                self.pair_multiplicity,
                self.flexible_multiplicity,
            )),
            "decorated factor multiplicities must be positive",
        )
        expected_word = tuple(sorted(
            fixed_anchor().indices
            + problem.seed_indices
            + self.port_columns
            + tuple(item.column for item in self.buffers)
            + self.flexible_columns
        ))
        _require(
            self.word == expected_word
            and len(self.word) == len(set(self.word)) == 23,
            "decorated canonical word does not contain 23 distinct literals",
        )

    @property
    def support_balanced(self) -> bool:
        return self.rho_mask ^ self.q_mask == self.s_mask

    @property
    def concrete_multiplicity(self) -> int:
        return (
            self.core_multiplicity
            * self.pair_multiplicity
            * self.flexible_multiplicity
        )

    @property
    def state_sha256(self) -> str:
        return stable_digest({
            "schema": "plan11_decorated_convolution_state_v1",
            "root_ordinal": self.root_ordinal,
            "U": list(self.U),
            "V": list(self.V),
            "W": list(self.W),
            "rho": hex(self.rho_mask),
            "q": hex(self.q_mask),
            "s": hex(self.s_mask),
            "port_cells": list(self.port_cells),
            "port_goals": list(self.port_goals),
            "port_profiles": list(self.port_profiles),
            "port_columns": list(self.port_columns),
            "buffers": [[
                item.goal, item.column, item.profile, hex(item.junk_mask),
                list(item.preimage_columns),
            ] for item in self.buffers],
            "flexible_columns": list(self.flexible_columns),
            "multiplicities": [
                self.core_multiplicity,
                self.pair_multiplicity,
                self.flexible_multiplicity,
            ],
            "word": list(self.word),
        })


def decorated_state_from_columns(
    root_ordinal: int,
    port_columns: Iterable[int],
    buffer_columns: Iterable[int],
    flexible_columns: Iterable[int],
    *,
    core_multiplicity: int = 1,
    pair_multiplicity: int = 1,
    flexible_multiplicity: int = 1,
) -> DecoratedConvolutionState:
    """Compile a decorated factor state from concrete literal addresses."""

    problem = _root_problem(root_ordinal)
    supplied_ports = tuple(port_columns)
    _require(len(supplied_ports) == 6, "state compiler needs six port columns")
    port_choices = tuple(_choice_by_column(problem, column)
                         for column in supplied_ports)
    port_rows = tuple(sorted(port_choices, key=lambda item: item.port_cell))
    _require(
        tuple(item.port_cell for item in port_rows) == problem.ports,
        "state compiler port tuple does not cover the six physical roles",
    )
    catalog = root_buffer_catalog(root_ordinal)
    by_buffer_column = {item.column: item for item in catalog.buffers}
    supplied_buffers = tuple(buffer_columns)
    _require(len(supplied_buffers) == 2, "state compiler needs two buffers")
    try:
        buffers = tuple(sorted(
            (BufferTermState.from_buffer(by_buffer_column[column])
             for column in supplied_buffers),
            key=lambda item: (item.goal, item.column),
        ))
    except KeyError as exc:
        raise Plan11TransportError(
            "state compiler received a non-buffer column"
        ) from exc
    W_columns = tuple(flexible_columns)
    _require(len(W_columns) == 5, "state compiler needs five flexible columns")
    U = tuple(sorted(choice.goal for choice in port_rows))
    V = tuple(item.goal for item in buffers)
    W = tuple(sorted(set(problem.unmatched_goals) - set(U) - set(V)))
    _require(len(W) == 5, "state compiler choices do not induce a 6/2/5 partition")
    # The public representation aligns flexible columns with sorted W.
    flexible_by_goal = {
        domain.goal: {option.column for option in domain.options}
        for domain in problem.flexible_domains
    }
    supplied_by_goal = {}
    for column in W_columns:
        matches = [goal for goal in W if column in flexible_by_goal[goal]]
        _require(len(matches) == 1, "flexible column has no unique W goal")
        supplied_by_goal[matches[0]] = column
    _require(len(supplied_by_goal) == 5, "flexible columns repeat a W goal")
    ordered_flexible = tuple(supplied_by_goal[goal] for goal in W)
    flexible_options = {
        domain.goal: {option.column: option for option in domain.options}
        for domain in problem.flexible_domains
    }
    rho = _xor(item.off_port_mask for item in port_rows)
    q = _xor(item.junk_mask for item in buffers)
    s = _xor(flexible_options[goal][column].junk_mask
             for goal, column in zip(W, ordered_flexible))
    word = tuple(sorted(
        fixed_anchor().indices
        + problem.seed_indices
        + tuple(item.column for item in port_rows)
        + tuple(item.column for item in buffers)
        + ordered_flexible
    ))
    return DecoratedConvolutionState(
        root_ordinal,
        U,
        V,
        W,
        rho,
        q,
        s,
        problem.ports,
        tuple(item.goal for item in port_rows),
        tuple(item.profile for item in port_rows),
        tuple(item.column for item in port_rows),
        buffers,  # type: ignore[arg-type]
        ordered_flexible,
        core_multiplicity,
        pair_multiplicity,
        flexible_multiplicity,
        word,
    )


def transport_decorated_state(
    transport: RootTransport,
    state: DecoratedConvolutionState,
) -> DecoratedConvolutionState:
    """Transport every literal factor, role, mask, profile, and preimage."""

    source, target = _transport_endpoints(transport)
    _require(
        type(state) is DecoratedConvolutionState
        and state.root_ordinal == source.root_ordinal,
        "decorated state belongs to a foreign source root",
    )
    symmetry = transport.symmetry
    cells = symmetry.cell_permutation()
    columns = column_permutation(symmetry)
    port_rows = tuple(sorted(
        (
            cells[port],
            cells[goal],
            symmetry.profile_image(profile),
            columns[column],
        )
        for port, goal, profile, column in zip(
            state.port_cells,
            state.port_goals,
            state.port_profiles,
            state.port_columns,
        )
    ))
    buffers = tuple(sorted((
        BufferTermState(
            cells[item.goal],
            columns[item.column],
            symmetry.profile_image(item.profile),
            _map_mask(item.junk_mask, cells),
            tuple(sorted(columns[column] for column in item.preimage_columns)),
        )
        for item in state.buffers
    ), key=lambda item: (item.goal, item.column)))
    flexible_rows = tuple(sorted(
        (cells[goal], columns[column])
        for goal, column in zip(state.W, state.flexible_columns)
    ))
    mapped = DecoratedConvolutionState(
        target.root_ordinal,
        tuple(sorted(cells[goal] for goal in state.U)),
        tuple(sorted(cells[goal] for goal in state.V)),
        tuple(sorted(cells[goal] for goal in state.W)),
        _map_mask(state.rho_mask, cells),
        _map_mask(state.q_mask, cells),
        _map_mask(state.s_mask, cells),
        tuple(row[0] for row in port_rows),
        tuple(row[1] for row in port_rows),
        tuple(row[2] for row in port_rows),
        tuple(row[3] for row in port_rows),
        buffers,  # type: ignore[arg-type]
        tuple(row[1] for row in flexible_rows),
        state.core_multiplicity,
        state.pair_multiplicity,
        state.flexible_multiplicity,
        apply_word(symmetry, state.word),
    )
    _require(
        mapped.support_balanced == state.support_balanced
        and mapped.concrete_multiplicity == state.concrete_multiplicity,
        "decorated transport changed support balance or multiplicity",
    )
    return mapped


@lru_cache(maxsize=1)
def plan11_transport_report() -> dict[str, object]:
    """Report the inherited cover and Plan-11 transport authority boundary."""

    inherited = root_transport_report()
    _require(
        inherited["root_count"] == 7_633
        and inherited["orbit_count"] == EXPECTED_ORBIT_COUNT
        and inherited["orbit_size_histogram"] == EXPECTED_ORBIT_SIZE_HISTOGRAM,
        "inherited root orbit cover changed",
    )
    return {
        "kind": "plan11_decorated_root_transport_v1",
        "root_count": inherited["root_count"],
        "orbit_count": inherited["orbit_count"],
        "orbit_size_histogram": inherited["orbit_size_histogram"],
        "root_transport_sha256": inherited["transport_sha256"],
        "complete_root_mathematical_counts_transportable": True,
        "complete_core_buckets_transportable": True,
        "complete_decorated_states_transportable": True,
        "individual_core_witnesses_transportable_by_reranking": True,
        "partial_core_intervals_transportable": False,
        "canonical_core_ordinals_transportable_without_reranking": False,
        "execution_counters_transportable": False,
    }


def verify_plan11_root_transport(
    transport: RootTransport,
    *,
    deep: bool = True,
) -> bool:
    """Replay the inherited literal dictionaries used by every Plan-11 role."""

    try:
        return verify_root_transport(transport, deep=deep)
    except (TypeError, ValueError) as exc:
        raise Plan11TransportError("inherited root transport replay failed") from exc


__all__ = [
    "BufferTermState",
    "DecoratedConvolutionState",
    "EXPECTED_ORBIT_COUNT",
    "EXPECTED_ORBIT_SIZE_HISTOGRAM",
    "Plan11TransportError",
    "RootTransport",
    "TransportedCoreBucket",
    "TransportedRootCounts",
    "anchor_root_transports",
    "decorated_state_from_columns",
    "plan11_transport_report",
    "transport_core_bucket",
    "transport_complete_root_counts",
    "transport_decorated_state",
    "verify_plan11_root_transport",
]
