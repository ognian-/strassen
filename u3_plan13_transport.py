"""Decorated fixed-anchor transport for Plan 13's repeated-port states.

The transported object is the *unordered* three-column set on one physical
port together with the five ordinary-port choices.  The source convention
chooses the least triple column as the six-core base, but that convention is
not equivariant.  Consequently every arrow maps all eight literal options,
sorts the target triple again, rebuilds and reranks the target six-core, and
recomputes ``rho``, both precursor distances, and the pair XOR.

Complete-root mathematical rows may be carried by the inherited root
bijection.  Partial ordinal intervals, local index IDs, and execution work
are deliberately not transportable.
"""

from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache
from typing import Iterable

from u3_anchor import anchored_roots, fixed_anchor
from u3_branch import stable_digest
from u3_j1m6 import (
    J1M6Core,
    J1M6Problem,
    NonlinearPortOption,
    core_at,
    problem_from_root,
    transversal_count,
)
from u3_plan10_transport import (
    EXPECTED_ORBIT_COUNT,
    EXPECTED_ORBIT_SIZE_HISTOGRAM,
    RootTransport,
    anchor_root_transports,
    root_transport_report,
    verify_root_transport,
)
from plan13_records import Plan13RootRow
from u3_symmetry import column_permutation, word_stabilizer


PLAN13_SUPPORT_RADIUS = 10
PLAN13_SUPPORT_THRESHOLD = 16
PLAN13_DIAGNOSTIC_RADIUS = 12
PLAN13_DIAGNOSTIC_THRESHOLD = 18


class Plan13TransportError(ValueError):
    """A repeated-port state or claimed transport is not literal."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise Plan13TransportError(message)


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


def _problem(root_ordinal: int) -> J1M6Problem:
    roots = anchored_roots()
    _require(
        type(root_ordinal) is int and 0 <= root_ordinal < len(roots),
        "repeated-port root lies outside the fixed-anchor atlas",
    )
    return problem_from_root(roots[root_ordinal])


def _option_by_column(
    problem: J1M6Problem, column: int,
) -> NonlinearPortOption:
    rows = tuple(
        option
        for domain in problem.port_domains
        for option in domain.options
        if option.column == column
    )
    _require(len(rows) == 1, "one-port column is absent or ambiguous at root")
    return rows[0]


@lru_cache(maxsize=256)
def _suffix_counter(problem_sha256: str, root_ordinal: int):
    problem = _problem(root_ordinal)
    _require(problem.problem_sha256 == problem_sha256,
             "core-rank cache received a foreign problem")
    goal_bits = {
        goal: 1 << index for index, goal in enumerate(problem.unmatched_goals)
    }

    @lru_cache(maxsize=None)
    def count(layer: int, used: int) -> int:
        if layer == len(problem.port_domains):
            return 1
        return sum(
            count(layer + 1, used | goal_bits[option.goal])
            for option in problem.port_domains[layer].options
            if not used & goal_bits[option.goal]
        )

    return goal_bits, count


def _rank_core(
    problem: J1M6Problem,
    choices: tuple[NonlinearPortOption, ...],
) -> int:
    """Rank a rebuilt target core in the canonical six-port order."""

    _require(
        len(choices) == len(problem.port_domains) == 6
        and tuple(choice.port_cell for choice in choices) == problem.ports,
        "reranked core does not contain one option per target port",
    )
    goal_bits, suffix = _suffix_counter(
        problem.problem_sha256, problem.root_ordinal,
    )
    rank = 0
    used = 0
    for layer, (domain, selected) in enumerate(
        zip(problem.port_domains, choices)
    ):
        found = False
        for option in domain.options:
            bit = goal_bits[option.goal]
            if used & bit:
                continue
            if option == selected:
                used |= bit
                found = True
                break
            rank += suffix(layer + 1, used | bit)
        _require(found, "target core repeats a goal or changed its option")
    _require(rank < transversal_count(problem),
             "reranked target core escaped its population")
    replay = core_at(problem, rank)
    _require(replay.choices == choices,
             "target core rank did not invert canonical unranking")
    return rank


@dataclass(frozen=True, slots=True)
class LiteralRepeatedPortState:
    """One base-free literal repeated-port configuration.

    ``triple_columns`` is the canonical target-local ordering.  The first
    entry is necessarily the distinguished-port choice in ``core_columns``.
    The origin digest is provenance and is the sole coordinate preserved
    verbatim by an inverse roundtrip.
    """

    origin_sha256: str
    root_ordinal: int
    problem_sha256: str
    core_ordinal: int
    core_columns: tuple[int, ...]
    core_goals: tuple[int, ...]
    core_profiles: tuple[str, ...]
    distinguished_port: int
    triple_columns: tuple[int, int, int]
    triple_goals: tuple[int, int, int]
    triple_profiles: tuple[str, str, str]
    triple_junk_masks: tuple[int, int, int]
    triple_off_port_masks: tuple[int, int, int]
    used_goals: tuple[int, ...]
    rho_mask: int
    first_precursor_mask: int
    first_distance: int
    second_precursor_mask: int
    second_distance: int
    pair_rhs_mask: int

    def __post_init__(self) -> None:
        _require(_is_digest(self.origin_sha256),
                 "repeated-port origin digest is malformed")
        problem = _problem(self.root_ordinal)
        _require(
            self.problem_sha256 == problem.problem_sha256
            and type(self.core_ordinal) is int
            and 0 <= self.core_ordinal < transversal_count(problem),
            "repeated-port state has a foreign problem or core ordinal",
        )
        core = core_at(problem, self.core_ordinal)
        _require(
            self.core_columns == core.columns
            and self.core_goals == core.goals
            and self.core_profiles
            == tuple(choice.profile for choice in core.choices)
            and self.rho_mask == core.rho_mask,
            "repeated-port core does not replay literally",
        )
        _require(
            self.distinguished_port in problem.ports
            and self.triple_columns == tuple(sorted(self.triple_columns))
            and len(set(self.triple_columns)) == 3,
            "repeated-port triple is not a sorted three-column set",
        )
        triple = tuple(
            _option_by_column(problem, column)
            for column in self.triple_columns
        )
        base = next(
            choice for choice in core.choices
            if choice.port_cell == self.distinguished_port
        )
        _require(
            all(option.port_cell == self.distinguished_port for option in triple)
            and triple[0] == base
            and self.triple_goals == tuple(option.goal for option in triple)
            and self.triple_profiles
            == tuple(option.profile for option in triple)
            and self.triple_junk_masks
            == tuple(option.junk_mask for option in triple)
            and self.triple_off_port_masks
            == tuple(option.off_port_mask for option in triple),
            "triple port, base, goal, profile, or masks do not replay",
        )
        all_goals = tuple(sorted(
            tuple(choice.goal for choice in core.choices)
            + tuple(option.goal for option in triple[1:])
        ))
        all_columns = core.columns + self.triple_columns[1:]
        _require(
            len(set(all_goals)) == len(all_goals) == 8
            and self.used_goals == all_goals
            and len(set(all_columns)) == 8,
            "repeated-port state does not use eight distinct goals/columns",
        )
        first = self.rho_mask ^ triple[1].off_port_mask
        second = self.rho_mask ^ triple[2].off_port_mask
        rhs = self.rho_mask ^ triple[1].off_port_mask ^ triple[2].off_port_mask
        _require(
            self.first_precursor_mask == first
            and self.first_distance == first.bit_count()
            and self.second_precursor_mask == second
            and self.second_distance == second.bit_count()
            and self.pair_rhs_mask == rhs
            and self.rho_mask.bit_count() % 2 == 0
            and self.first_distance % 2 == 0
            and self.second_distance % 2 == 0
            and self.pair_rhs_mask.bit_count() % 2 == 0,
            "repeated-port precursor distances or pair XOR are incorrect",
        )

    @property
    def state_sha256(self) -> str:
        return stable_digest(self.to_data())

    @property
    def base_column(self) -> int:
        return self.triple_columns[0]

    @property
    def extra_columns(self) -> tuple[int, int]:
        return self.triple_columns[1:]

    def to_data(self) -> dict[str, object]:
        return {
            "schema": "plan13_literal_repeated_port_transport_state_v1",
            "origin_sha256": self.origin_sha256,
            "root_ordinal": self.root_ordinal,
            "problem_sha256": self.problem_sha256,
            "core_ordinal": self.core_ordinal,
            "core_columns": list(self.core_columns),
            "core_goals": list(self.core_goals),
            "core_profiles": list(self.core_profiles),
            "distinguished_port": self.distinguished_port,
            "triple_columns": list(self.triple_columns),
            "triple_goals": list(self.triple_goals),
            "triple_profiles": list(self.triple_profiles),
            "triple_junk_masks": [hex(mask) for mask in self.triple_junk_masks],
            "triple_off_port_masks": [
                hex(mask) for mask in self.triple_off_port_masks
            ],
            "used_goals": list(self.used_goals),
            "rho": hex(self.rho_mask),
            "first_precursor": [
                hex(self.first_precursor_mask), self.first_distance,
            ],
            "second_precursor": [
                hex(self.second_precursor_mask), self.second_distance,
            ],
            "pair_rhs": hex(self.pair_rhs_mask),
        }


def repeated_port_state_from_literal(
    root_ordinal: int,
    core_ordinal: int,
    extra_columns: tuple[int, int],
    *,
    origin_sha256: str | None = None,
) -> LiteralRepeatedPortState:
    """Compile a state and enforce the unique least-column orientation."""

    problem = _problem(root_ordinal)
    _require(
        type(core_ordinal) is int
        and 0 <= core_ordinal < transversal_count(problem)
        and type(extra_columns) is tuple
        and len(extra_columns) == 2,
        "literal repeated-port address is malformed",
    )
    core = core_at(problem, core_ordinal)
    extras = tuple(_option_by_column(problem, column)
                   for column in extra_columns)
    _require(
        extras[0].port_cell == extras[1].port_cell
        and extras[0].port_cell in problem.ports,
        "extra options do not share one physical port",
    )
    port = extras[0].port_cell
    base = next(choice for choice in core.choices if choice.port_cell == port)
    triple = tuple(sorted((base, *extras), key=lambda option: option.column))
    _require(
        triple[0] == base
        and tuple(option.column for option in extras)
        == tuple(sorted(option.column for option in extras)),
        "literal state is not in least-column orientation",
    )
    origin = origin_sha256 or stable_digest({
        "schema": "plan13_literal_repeated_port_origin_v1",
        "root_ordinal": root_ordinal,
        "core_ordinal": core_ordinal,
        "triple_columns": [option.column for option in triple],
    })
    first = core.rho_mask ^ triple[1].off_port_mask
    second = core.rho_mask ^ triple[2].off_port_mask
    return LiteralRepeatedPortState(
        origin,
        root_ordinal,
        problem.problem_sha256,
        core.ordinal,
        core.columns,
        core.goals,
        tuple(choice.profile for choice in core.choices),
        port,
        tuple(option.column for option in triple),
        tuple(option.goal for option in triple),
        tuple(option.profile for option in triple),
        tuple(option.junk_mask for option in triple),
        tuple(option.off_port_mask for option in triple),
        tuple(sorted(core.goals + tuple(option.goal for option in triple[1:]))),
        core.rho_mask,
        first,
        first.bit_count(),
        second,
        second.bit_count(),
        core.rho_mask ^ triple[1].off_port_mask ^ triple[2].off_port_mask,
    )


def transport_repeated_port_state(
    transport: RootTransport,
    state: LiteralRepeatedPortState,
) -> LiteralRepeatedPortState:
    """Map all eight options, then reselect and rerank the target base."""

    _require(type(transport) is RootTransport,
             "repeated-port arrow is untyped")
    _require(
        type(state) is LiteralRepeatedPortState
        and state.root_ordinal == transport.representative_ordinal,
        "repeated-port state belongs to a foreign source root",
    )
    source = _problem(transport.representative_ordinal)
    target = _problem(transport.target_ordinal)
    cells = transport.symmetry.cell_permutation()
    columns = column_permutation(transport.symmetry)

    mapped_core_options = {
        choice.port_cell: _option_by_column(target, columns[choice.column])
        for choice in core_at(source, state.core_ordinal).choices
    }
    mapped_triple = tuple(
        sorted(
            (_option_by_column(target, columns[column])
             for column in state.triple_columns),
            key=lambda option: option.column,
        )
    )
    target_port = cells[state.distinguished_port]
    _require(
        all(option.port_cell == target_port for option in mapped_triple),
        "transported unordered triple split across target ports",
    )
    # Replace the mapped source base by the new least target member.  This is
    # the critical non-equivariant orientation step.
    mapped_core_options.pop(state.distinguished_port)
    target_choices_by_port = {
        option.port_cell: option for option in mapped_core_options.values()
    }
    target_choices_by_port[target_port] = mapped_triple[0]
    target_choices = tuple(
        target_choices_by_port[port] for port in target.ports
    )
    target_ordinal = _rank_core(target, target_choices)
    output = repeated_port_state_from_literal(
        target.root_ordinal,
        target_ordinal,
        (mapped_triple[1].column, mapped_triple[2].column),
        origin_sha256=state.origin_sha256,
    )
    _require(
        output.distinguished_port == target_port
        and set(output.triple_columns)
        == {columns[column] for column in state.triple_columns}
        and output.used_goals
        == tuple(sorted(cells[goal] for goal in state.used_goals))
        and output.rho_mask
        == _xor(option.off_port_mask for option in target_choices)
        and output.pair_rhs_mask
        == _map_mask(
            state.rho_mask
            ^ state.triple_off_port_masks[1]
            ^ state.triple_off_port_masks[2],
            cells,
        ),
        "target reorientation did not reconstruct the literal image",
    )
    return output


def _compatible_extras(
    problem: J1M6Problem,
    core: J1M6Core,
    port: int,
) -> tuple[tuple[int, int], ...]:
    base = next(choice for choice in core.choices if choice.port_cell == port)
    used = set(core.goals)
    domain = next(domain for domain in problem.port_domains
                  if domain.port_cell == port)
    options = tuple(option for option in domain.options
                    if option.column > base.column and option.goal not in used)
    return tuple(
        (left.column, right.column)
        for index, left in enumerate(options)
        for right in options[index + 1:]
        if left.goal != right.goal
    )


@dataclass(frozen=True, slots=True)
class RepeatedPortTransportControl:
    label: str
    transport: RootTransport
    source: LiteralRepeatedPortState
    mapped: LiteralRepeatedPortState
    changes_port: bool
    changes_base_member: bool

    def __post_init__(self) -> None:
        _require(self.label in {"port_change", "base_and_port_change"},
                 "transport control label is foreign")
        columns = column_permutation(self.transport.symmetry)
        expected_mapped_base = columns[self.source.base_column]
        _require(
            self.mapped == transport_repeated_port_state(
                self.transport, self.source,
            )
            and self.changes_port
            == (self.source.distinguished_port
                != self.mapped.distinguished_port)
            and self.changes_base_member
            == (expected_mapped_base != self.mapped.base_column),
            "transport control annotations are not literal",
        )


@lru_cache(maxsize=1)
def plan13_transport_controls() -> tuple[RepeatedPortTransportControl, ...]:
    """Find explicit real arrows for port change and target base change."""

    port_only = None
    base_change = None
    for arrow in anchor_root_transports():
        if arrow.representative_ordinal == arrow.target_ordinal:
            continue
        problem = _problem(arrow.representative_ordinal)
        core = core_at(problem, 0)
        cells = arrow.symmetry.cell_permutation()
        mapped_columns = column_permutation(arrow.symmetry)
        for port in problem.ports:
            if cells[port] == port:
                continue
            for extras in _compatible_extras(problem, core, port):
                source = repeated_port_state_from_literal(
                    problem.root_ordinal, 0, extras,
                )
                mapped = transport_repeated_port_state(arrow, source)
                changes_base = (
                    mapped_columns[source.base_column] != mapped.base_column
                )
                control = RepeatedPortTransportControl(
                    "base_and_port_change" if changes_base else "port_change",
                    arrow,
                    source,
                    mapped,
                    True,
                    changes_base,
                )
                if changes_base and base_change is None:
                    base_change = control
                if not changes_base and port_only is None:
                    port_only = control
                break
            if port_only is not None and base_change is not None:
                break
        if port_only is not None and base_change is not None:
            break
    _require(port_only is not None and base_change is not None,
             "explicit base/port-changing controls disappeared")
    return (port_only, base_change)


@dataclass(frozen=True, slots=True)
class TransportedRepeatedPortClosure:
    """A complete empty root theorem carried without execution metadata."""

    transport_id: str
    source_report_sha256: str
    source_root_ordinal: int
    target_root_ordinal: int
    support_radius: int
    support_threshold: int
    GF2_support_word_count: int

    def __post_init__(self) -> None:
        _require(
            _is_digest(self.transport_id)
            and _is_digest(self.source_report_sha256)
            and type(self.source_root_ordinal) is int
            and type(self.target_root_ordinal) is int
            and self.support_radius == PLAN13_SUPPORT_RADIUS
            and self.support_threshold == PLAN13_SUPPORT_THRESHOLD
            and self.GF2_support_word_count == 0,
            "transported repeated-port closure is malformed",
        )

    @property
    def execution_counters_transported(self) -> bool:
        return False


def transport_complete_repeated_port_closure(
    transport: RootTransport,
    row: Plan13RootRow,
    *,
    execution_counters: object = None,
) -> TransportedRepeatedPortClosure:
    """Carry only an exact completed empty-root conclusion."""

    _require(type(transport) is RootTransport,
             "closure arrow is untyped")
    _require(execution_counters is None,
             "execution work is not transportable")
    _require(
        type(row) is Plan13RootRow
        and row.root_ordinal == transport.representative_ordinal
        and row.processed_core_count == row.total_core_count
        and row.downstream_complete
        and row.coefficient_complete
        and row.GF2_support_word_count == 0,
        "repeated-port closure lacks a complete empty source root",
    )
    return TransportedRepeatedPortClosure(
        transport.transport_id,
        row.report_sha256,
        row.root_ordinal,
        transport.target_ordinal,
        PLAN13_SUPPORT_RADIUS,
        PLAN13_SUPPORT_THRESHOLD,
        0,
    )


@lru_cache(maxsize=1)
def plan13_transport_control_report() -> dict[str, object]:
    rows = []
    for control in plan13_transport_controls():
        arrow = control.transport
        reverse = RootTransport(
            arrow.target_ordinal,
            arrow.representative_ordinal,
            arrow.symmetry.inverse(),
        )
        roundtrip = transport_repeated_port_state(reverse, control.mapped)
        _require(roundtrip == control.source,
                 "repeated-port inverse roundtrip changed the literal state")
        rows.append({
            "label": control.label,
            "source_root": arrow.representative_ordinal,
            "target_root": arrow.target_ordinal,
            "transport_id": arrow.transport_id,
            "source_state_sha256": control.source.state_sha256,
            "target_state_sha256": control.mapped.state_sha256,
            "source_port": control.source.distinguished_port,
            "target_port": control.mapped.distinguished_port,
            "source_triple": list(control.source.triple_columns),
            "mapped_source_base": column_permutation(arrow.symmetry)[
                control.source.base_column
            ],
            "target_triple": list(control.mapped.triple_columns),
            "target_base": control.mapped.base_column,
            "changes_port": control.changes_port,
            "changes_base_member": control.changes_base_member,
            "inverse_roundtrip": True,
        })
    payload = {
        "schema": "plan13_repeated_port_transport_controls_v1",
        "rows": rows,
        "port_changing_control_count": sum(row["changes_port"] for row in rows),
        "base_changing_control_count": sum(
            row["changes_base_member"] for row in rows
        ),
        "inverse_roundtrip_count": len(rows),
    }
    return {**payload, "controls_sha256": stable_digest(payload)}


@lru_cache(maxsize=1)
def plan13_transport_report() -> dict[str, object]:
    inherited = root_transport_report()
    stabilizer_order = len(word_stabilizer(fixed_anchor().indices))
    controls = plan13_transport_control_report()
    _require(
        stabilizer_order == 12
        and inherited["root_count"] == 7_633
        and inherited["orbit_count"] == EXPECTED_ORBIT_COUNT
        and inherited["orbit_size_histogram"]
        == EXPECTED_ORBIT_SIZE_HISTOGRAM
        and controls["port_changing_control_count"] >= 1
        and controls["base_changing_control_count"] >= 1,
        "fixed-anchor repeated-port transport authority changed",
    )
    return {
        "kind": "plan13_repeated_port_transport_authority_v1",
        "anchor_stabilizer_order": stabilizer_order,
        "canonical_root_arrow_count": inherited["root_count"],
        "orbit_count": inherited["orbit_count"],
        "orbit_size_histogram": inherited["orbit_size_histogram"],
        "root_transport_sha256": inherited["transport_sha256"],
        "least_column_orientation_equivariant": False,
        "unordered_triple_reoriented_at_target": True,
        "target_core_rebuilt_and_reranked": True,
        "target_rho_and_precursors_recomputed": True,
        "literal_positive_states_transportable_after_replay": True,
        "complete_root_mathematical_results_transportable": True,
        "partial_core_intervals_transportable": False,
        "source_core_ordinals_transportable_without_reranking": False,
        "dense_candidate_ids_transportable": False,
        "execution_counters_transportable": False,
        "controls": controls,
    }


def verify_repeated_port_arrow(
    transport: RootTransport,
    state: LiteralRepeatedPortState,
) -> bool:
    """Deep-check one decorated arrow and its inverse."""

    try:
        verify_root_transport(transport, deep=True)
    except (TypeError, ValueError) as exc:
        raise Plan13TransportError("inherited root arrow failed") from exc
    mapped = transport_repeated_port_state(transport, state)
    reverse = RootTransport(
        transport.target_ordinal,
        transport.representative_ordinal,
        transport.symmetry.inverse(),
    )
    _require(transport_repeated_port_state(reverse, mapped) == state,
             "decorated repeated-port inverse control failed")
    return True


__all__ = [
    "PLAN13_DIAGNOSTIC_RADIUS", "PLAN13_DIAGNOSTIC_THRESHOLD",
    "PLAN13_SUPPORT_RADIUS", "PLAN13_SUPPORT_THRESHOLD",
    "LiteralRepeatedPortState", "Plan13TransportError",
    "RepeatedPortTransportControl", "TransportedRepeatedPortClosure",
    "plan13_transport_control_report",
    "plan13_transport_controls", "plan13_transport_report",
    "repeated_port_state_from_literal",
    "transport_complete_repeated_port_closure",
    "transport_repeated_port_state",
    "verify_repeated_port_arrow",
]
