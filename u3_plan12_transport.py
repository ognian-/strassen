"""Literal fixed-anchor transport for Plan 12's precursor code.

The mathematical symmetry authority is the same twelve-element setwise
stabilizer of the supplied Strassen anchor used by Plans 10 and 11.  Its
canonical atlas contains one leader-to-target arrow for each of the 7,633
fixed-anchor roots.  Plan 12 adds transport of the literal one-core/one-buffer
state

``(U, rho, b, p=rho^b, distance)``

and of the two complete-root conclusions that use it: a threshold-18 minimum
and an empty radius-eleven precursor census.  Canonical core ordinals are
reranked at the target.  Dense incidence-index IDs, partial intervals, and
execution counters are deliberately absent.

The public 24-arrow control set is only a deterministic cross-orbit test
battery.  It is not a claim that the anchor stabilizer has order 24.
"""

from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache
from typing import Iterable

from u3_anchor import anchored_roots, fixed_anchor
from u3_branch import stable_digest
from u3_j1m6 import J1M6Core, core_at, problem_from_root, transversal_count
from u3_j1m7_buffers import root_buffer_catalog
from u3_plan10_transport import (
    EXPECTED_ORBIT_COUNT,
    EXPECTED_ORBIT_SIZE_HISTOGRAM,
    RootTransport,
    anchor_root_transports,
    root_transport_report,
)
from u3_plan11_core import Plan11CoreBucket
from u3_plan11_transport import (
    transport_core_bucket,
    verify_plan11_root_transport,
)
from u3_plan12_precursor import (
    PLAN12_PRECURSOR_RADIUS,
    PrecursorWitness,
    RootPrecursorReport,
    precursor_distance,
    replay_precursor_witness,
)
from u3_symmetry import U3Symmetry, column_permutation, word_stabilizer


PLAN12_RESIDUAL_THRESHOLD = 18
PLAN12_EXACT_EMPTY_LOWER_BOUND = 13
PLAN12_CONTROL_ARROW_COUNT = 24


class Plan12TransportError(ValueError):
    """A precursor state, symmetry arrow, or completeness claim is invalid."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise Plan12TransportError(message)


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


def _problem(root_ordinal: int):
    roots = anchored_roots()
    _require(
        type(root_ordinal) is int and 0 <= root_ordinal < len(roots),
        "precursor-state root lies outside the fixed-anchor atlas",
    )
    return problem_from_root(roots[root_ordinal])


def _buffer_by_column(root_ordinal: int, column: int):
    rows = tuple(
        item for item in root_buffer_catalog(root_ordinal).buffers
        if item.column == column
    )
    _require(len(rows) == 1, "buffer column is absent or ambiguous at its root")
    return rows[0]


def _bucket_for_core(core: J1M6Core) -> Plan11CoreBucket:
    profiles = tuple(choice.profile for choice in core.choices)
    return Plan11CoreBucket(
        core.problem_sha256,
        core.root_ordinal,
        tuple(sorted(core.goals)),
        core.rho_mask,
        core.rho_mask.bit_count(),
        core.nu_222,
        profiles,
        1,
        core.ordinal,
        core.columns,
        core.goals,
        core.core_sha256,
    )


@dataclass(frozen=True, slots=True)
class LiteralPrecursorState:
    """One live core/buffer precursor state, independent of local buckets.

    ``origin_sha256`` is provenance only and is preserved under a roundtrip.
    All target-local fields are reconstructed and checked against the live
    one-port and zero-port dictionaries in ``__post_init__``.
    """

    origin_sha256: str
    root_ordinal: int
    problem_sha256: str
    core_ordinal: int
    core_columns: tuple[int, ...]
    port_goals: tuple[int, ...]
    port_profiles: tuple[str, ...]
    used_goals: tuple[int, ...]
    rho_mask: int
    buffer_goal: int
    buffer_column: int
    buffer_profile: str
    buffer_mask: int
    buffer_preimage_columns: tuple[int, ...]
    overlap: int
    precursor_mask: int
    distance: int

    def __post_init__(self) -> None:
        _require(_is_digest(self.origin_sha256), "state origin digest is malformed")
        problem = _problem(self.root_ordinal)
        _require(
            self.problem_sha256 == problem.problem_sha256
            and type(self.core_ordinal) is int
            and 0 <= self.core_ordinal < transversal_count(problem),
            "state problem identity or core ordinal is foreign",
        )
        core = core_at(problem, self.core_ordinal)
        _require(
            self.core_columns == core.columns
            and self.port_goals == core.goals
            and self.port_profiles
            == tuple(choice.profile for choice in core.choices)
            and self.used_goals == tuple(sorted(core.goals))
            and len(self.used_goals) == len(set(self.used_goals)) == 6
            and self.rho_mask == core.rho_mask
            and self.rho_mask.bit_count() % 2 == 0,
            "state core roles, profiles, goals, or rho do not replay",
        )
        buffer = _buffer_by_column(self.root_ordinal, self.buffer_column)
        _require(
            self.buffer_goal == buffer.goal
            and self.buffer_goal not in self.used_goals
            and self.buffer_profile == buffer.profile
            and self.buffer_mask == buffer.junk_mask
            and self.buffer_preimage_columns == buffer.preimage_columns
            and self.buffer_mask.bit_count() in (3, 7),
            "state zero-port buffer does not replay literally",
        )
        _require(
            self.overlap == (self.rho_mask & self.buffer_mask).bit_count()
            and self.precursor_mask == self.rho_mask ^ self.buffer_mask
            and self.distance == self.precursor_mask.bit_count()
            and self.distance == precursor_distance(
                self.rho_mask, self.buffer_mask
            )
            and self.distance % 2 == 1,
            "state precursor mask, overlap, parity, or distance is incorrect",
        )

    @property
    def state_sha256(self) -> str:
        return stable_digest(self.to_data())

    def to_data(self) -> dict[str, object]:
        return {
            "schema": "plan12_literal_precursor_transport_state_v1",
            "origin_sha256": self.origin_sha256,
            "root_ordinal": self.root_ordinal,
            "problem_sha256": self.problem_sha256,
            "core_ordinal": self.core_ordinal,
            "core_columns": list(self.core_columns),
            "port_goals": list(self.port_goals),
            "port_profiles": list(self.port_profiles),
            "used_goals": list(self.used_goals),
            "rho": hex(self.rho_mask),
            "buffer": [
                self.buffer_goal,
                self.buffer_column,
                self.buffer_profile,
                hex(self.buffer_mask),
                list(self.buffer_preimage_columns),
            ],
            "overlap": self.overlap,
            "precursor": hex(self.precursor_mask),
            "distance": self.distance,
        }


def precursor_state_from_literal(
    root_ordinal: int,
    core_ordinal: int,
    buffer_column: int,
    *,
    origin_sha256: str | None = None,
) -> LiteralPrecursorState:
    """Compile one live state without inventing shadow/bucket authority."""

    problem = _problem(root_ordinal)
    _require(
        type(core_ordinal) is int
        and 0 <= core_ordinal < transversal_count(problem),
        "literal precursor core ordinal is outside its root",
    )
    core = core_at(problem, core_ordinal)
    buffer = _buffer_by_column(root_ordinal, buffer_column)
    _require(buffer.goal not in core.goals, "literal precursor reuses a core goal")
    origin = origin_sha256 or stable_digest({
        "schema": "plan12_literal_precursor_origin_v1",
        "root_ordinal": root_ordinal,
        "core_ordinal": core_ordinal,
        "buffer_column": buffer_column,
    })
    precursor = core.rho_mask ^ buffer.junk_mask
    return LiteralPrecursorState(
        origin,
        root_ordinal,
        problem.problem_sha256,
        core.ordinal,
        core.columns,
        core.goals,
        tuple(choice.profile for choice in core.choices),
        tuple(sorted(core.goals)),
        core.rho_mask,
        buffer.goal,
        buffer.column,
        buffer.profile,
        buffer.junk_mask,
        buffer.preimage_columns,
        (core.rho_mask & buffer.junk_mask).bit_count(),
        precursor,
        precursor.bit_count(),
    )


def precursor_state_from_witness(
    witness: PrecursorWitness,
) -> LiteralPrecursorState:
    """Drop only local shadow IDs after replaying a Plan-12 witness."""

    _require(type(witness) is PrecursorWitness, "minimum witness is untyped")
    try:
        replay_precursor_witness(witness)
    except (TypeError, ValueError) as exc:
        raise Plan12TransportError("source precursor witness did not replay") from exc
    state = precursor_state_from_literal(
        witness.root_ordinal,
        witness.core_ordinal,
        witness.buffer_column,
        origin_sha256=witness.witness_sha256,
    )
    _require(
        state.core_columns == witness.core_columns
        and state.used_goals == witness.used_goals
        and state.rho_mask == witness.rho_mask
        and state.buffer_goal == witness.buffer_goal
        and state.buffer_mask == witness.buffer_mask
        and state.overlap == witness.overlap
        and state.precursor_mask == witness.precursor_mask
        and state.distance == witness.distance,
        "witness and reconstructed literal precursor state disagree",
    )
    return state


def transport_precursor_state(
    transport: RootTransport,
    state: LiteralPrecursorState,
) -> LiteralPrecursorState:
    """Map and rerank every literal coordinate of one precursor state."""

    _require(type(transport) is RootTransport, "precursor arrow is untyped")
    _require(
        type(state) is LiteralPrecursorState
        and state.root_ordinal == transport.representative_ordinal,
        "precursor state belongs to a foreign source root",
    )
    source = _problem(transport.representative_ordinal)
    target = _problem(transport.target_ordinal)
    core = core_at(source, state.core_ordinal)
    try:
        mapped_core = transport_core_bucket(
            transport,
            _bucket_for_core(core),
            source_interval=(0, transversal_count(source)),
        )
    except (TypeError, ValueError) as exc:
        raise Plan12TransportError("one-port precursor core did not transport") from exc

    cells = transport.symmetry.cell_permutation()
    columns = column_permutation(transport.symmetry)
    target_buffer = _buffer_by_column(
        target.root_ordinal, columns[state.buffer_column]
    )
    _require(
        target_buffer.goal == cells[state.buffer_goal]
        and target_buffer.profile
        == transport.symmetry.profile_image(state.buffer_profile)
        and target_buffer.junk_mask == _map_mask(state.buffer_mask, cells)
        and target_buffer.preimage_columns
        == tuple(sorted(columns[column]
                        for column in state.buffer_preimage_columns)),
        "zero-port precursor buffer is not equivariant",
    )
    mapped_rho = _map_mask(state.rho_mask, cells)
    mapped_precursor = _map_mask(state.precursor_mask, cells)
    output = LiteralPrecursorState(
        state.origin_sha256,
        target.root_ordinal,
        target.problem_sha256,
        mapped_core.mapped_witness_ordinal,
        mapped_core.mapped_witness_columns,
        mapped_core.mapped_witness_goals,
        mapped_core.profiles,
        mapped_core.used_goals,
        mapped_rho,
        target_buffer.goal,
        target_buffer.column,
        target_buffer.profile,
        target_buffer.junk_mask,
        target_buffer.preimage_columns,
        state.overlap,
        mapped_precursor,
        state.distance,
    )
    _require(
        output.used_goals
        == tuple(sorted(cells[goal] for goal in state.used_goals))
        and output.rho_mask == mapped_rho
        and output.precursor_mask
        == output.rho_mask ^ output.buffer_mask
        and output.overlap == state.overlap
        and output.distance == state.distance,
        "precursor transport changed U, rho, p, overlap, or distance",
    )
    return output


def transport_precursor_witness(
    transport: RootTransport,
    witness: PrecursorWitness,
) -> LiteralPrecursorState:
    """Replay and transport a Plan-12 minimum/incidence witness."""

    return transport_precursor_state(
        transport, precursor_state_from_witness(witness)
    )


@dataclass(frozen=True, slots=True)
class TransportedPrecursorMinimum:
    """A complete threshold-18 minimum carried by a root bijection."""

    transport_id: str
    source_report_sha256: str
    source_root_ordinal: int
    target_root_ordinal: int
    residual_threshold: int
    minimum_distance: int
    state: LiteralPrecursorState

    def __post_init__(self) -> None:
        _require(
            _is_digest(self.transport_id)
            and _is_digest(self.source_report_sha256)
            and type(self.source_root_ordinal) is int
            and type(self.target_root_ordinal) is int
            and self.residual_threshold == PLAN12_RESIDUAL_THRESHOLD
            and type(self.minimum_distance) is int
            and self.minimum_distance % 2 == 1
            and type(self.state) is LiteralPrecursorState
            and self.state.root_ordinal == self.target_root_ordinal
            and self.state.distance == self.minimum_distance,
            "transported threshold-18 minimum is malformed",
        )

    @property
    def authority(self) -> str:
        return "complete_threshold18_minimum_under_literal_root_bijection"


def transport_minimum_precursor(
    transport: RootTransport,
    report: RootPrecursorReport,
) -> TransportedPrecursorMinimum:
    """Transport a minimum only from a complete source-root census."""

    _require(type(transport) is RootTransport, "minimum arrow is untyped")
    _require(
        type(report) is RootPrecursorReport
        and report.root_ordinal == transport.representative_ordinal
        and report.complete_root
        and report.processed_core_count == report.total_core_count
        and report.minimum_witness is not None
        and report.threshold18_minimum_distance
        == report.minimum_witness.distance,
        "threshold minimum lacks complete source-root authority",
    )
    mapped = transport_precursor_witness(transport, report.minimum_witness)
    return TransportedPrecursorMinimum(
        transport.transport_id,
        report.report_sha256,
        report.root_ordinal,
        transport.target_ordinal,
        PLAN12_RESIDUAL_THRESHOLD,
        report.minimum_witness.distance,
        mapped,
    )


@dataclass(frozen=True, slots=True)
class TransportedPrecursorClosure:
    """An empty radius-11 result carried without execution metadata."""

    transport_id: str
    source_report_sha256: str
    source_root_ordinal: int
    target_root_ordinal: int
    residual_threshold: int
    radius: int
    radius_enumerator: tuple[int, int, int, int, int, int]
    exact_root_lower_bound: int

    def __post_init__(self) -> None:
        _require(
            _is_digest(self.transport_id)
            and _is_digest(self.source_report_sha256)
            and type(self.source_root_ordinal) is int
            and type(self.target_root_ordinal) is int
            and self.residual_threshold == PLAN12_RESIDUAL_THRESHOLD
            and self.radius == PLAN12_PRECURSOR_RADIUS
            and self.radius_enumerator == (0, 0, 0, 0, 0, 0)
            and self.exact_root_lower_bound
            == PLAN12_EXACT_EMPTY_LOWER_BOUND,
            "transported precursor closure is malformed",
        )

    @property
    def all_core_radius_complete(self) -> bool:
        # Residuals above 18 have distance at least 20-7=13.
        return True

    @property
    def execution_counters_transported(self) -> bool:
        return False


def transport_complete_precursor_closure(
    transport: RootTransport,
    report: RootPrecursorReport,
    *,
    execution_counters: object = None,
) -> TransportedPrecursorClosure:
    """Carry a complete empty radius-11 theorem to one target root."""

    _require(type(transport) is RootTransport, "closure arrow is untyped")
    _require(
        execution_counters is None,
        "execution counters are performed work and are not transportable",
    )
    _require(
        type(report) is RootPrecursorReport
        and report.root_ordinal == transport.representative_ordinal
        and report.complete_root
        and report.processed_core_count == report.total_core_count
        and report.radius11_empty
        and report.radius11_enumerator == (0, 0, 0, 0, 0, 0)
        and report.exact_root_lower_bound
        == PLAN12_EXACT_EMPTY_LOWER_BOUND,
        "precursor closure lacks a complete empty source-root census",
    )
    return TransportedPrecursorClosure(
        transport.transport_id,
        report.report_sha256,
        report.root_ordinal,
        transport.target_ordinal,
        PLAN12_RESIDUAL_THRESHOLD,
        PLAN12_PRECURSOR_RADIUS,
        report.radius11_enumerator,
        PLAN12_EXACT_EMPTY_LOWER_BOUND,
    )


@lru_cache(maxsize=1)
def plan12_transport_control_arrows() -> tuple[RootTransport, ...]:
    """Choose 24 nonidentity arrows from 24 distinct root orbits."""

    output = []
    seen_representatives: set[int] = set()
    for arrow in anchor_root_transports():
        if (
            arrow.representative_ordinal == arrow.target_ordinal
            or arrow.representative_ordinal in seen_representatives
        ):
            continue
        output.append(arrow)
        seen_representatives.add(arrow.representative_ordinal)
        if len(output) == PLAN12_CONTROL_ARROW_COUNT:
            break
    typed = tuple(output)
    _require(
        len(typed) == PLAN12_CONTROL_ARROW_COUNT
        and len({row.representative_ordinal for row in typed})
        == PLAN12_CONTROL_ARROW_COUNT
        and len({row.target_ordinal for row in typed})
        == PLAN12_CONTROL_ARROW_COUNT
        and all(row.representative_ordinal != row.target_ordinal for row in typed),
        "24-arrow precursor transport battery changed",
    )
    return typed


def precursor_transport_control_state(root_ordinal: int) -> LiteralPrecursorState:
    """Use the closest unused buffer to canonical core zero as a test state.

    This is a literal C-times-one-Z control only.  It is not called the
    threshold-18 or all-core minimum.
    """

    problem = _problem(root_ordinal)
    core = core_at(problem, 0)
    buffers = tuple(
        item for item in root_buffer_catalog(root_ordinal).buffers
        if item.goal not in core.goals
    )
    _require(bool(buffers), "control core has no compatible zero-port buffer")
    buffer = min(buffers, key=lambda item: (
        precursor_distance(core.rho_mask, item.junk_mask),
        item.goal,
        item.column,
    ))
    origin = stable_digest({
        "schema": "plan12_C_times_Z_transport_control_origin_v1",
        "root_ordinal": root_ordinal,
        "core_ordinal": 0,
        "selection": "minimum_compatible_buffer_for_fixed_core_only",
        "buffer_column": buffer.column,
    })
    return precursor_state_from_literal(
        root_ordinal, 0, buffer.column, origin_sha256=origin
    )


@lru_cache(maxsize=1)
def plan12_transport_control_report() -> dict[str, object]:
    """Replay the deterministic 24-arrow battery and every inverse."""

    rows = []
    for arrow in plan12_transport_control_arrows():
        try:
            verify_plan11_root_transport(arrow, deep=False)
        except (TypeError, ValueError) as exc:
            raise Plan12TransportError("inherited root arrow failed replay") from exc
        source = precursor_transport_control_state(
            arrow.representative_ordinal
        )
        mapped = transport_precursor_state(arrow, source)
        reverse = RootTransport(
            arrow.target_ordinal,
            arrow.representative_ordinal,
            arrow.symmetry.inverse(),
        )
        roundtrip = transport_precursor_state(reverse, mapped)
        _require(roundtrip == source, "precursor inverse roundtrip changed state")
        rows.append([
            arrow.representative_ordinal,
            arrow.target_ordinal,
            arrow.transport_id,
            source.state_sha256,
            mapped.state_sha256,
            source.distance,
            mapped.distance,
        ])
    payload = {
        "schema": "plan12_C_times_Z_transport_control_battery_v1",
        "control_arrow_count": len(rows),
        "distinct_representative_count": len({row[0] for row in rows}),
        "distinct_target_count": len({row[1] for row in rows}),
        "all_nonidentity": all(row[0] != row[1] for row in rows),
        "inverse_roundtrip_count": len(rows),
        "control_state_selection": (
            "minimum compatible buffer for fixed core ordinal zero; "
            "transport test only"
        ),
        "rows": rows,
    }
    return {
        "kind": "plan12_C_times_Z_transport_controls",
        **payload,
        "controls_sha256": stable_digest(payload),
    }


@lru_cache(maxsize=1)
def plan12_transport_report() -> dict[str, object]:
    """State the exact symmetry authority and the separate test battery."""

    inherited = root_transport_report()
    stabilizer_order = len(word_stabilizer(fixed_anchor().indices))
    _require(
        stabilizer_order == 12
        and inherited["root_count"] == 7_633
        and inherited["orbit_count"] == EXPECTED_ORBIT_COUNT
        and inherited["orbit_size_histogram"]
        == EXPECTED_ORBIT_SIZE_HISTOGRAM,
        "inherited fixed-anchor symmetry authority changed",
    )
    controls = plan12_transport_control_arrows()
    return {
        "kind": "plan12_precursor_transport_authority_v1",
        "anchor_stabilizer_order": stabilizer_order,
        "canonical_root_arrow_count": inherited["root_count"],
        "orbit_count": inherited["orbit_count"],
        "orbit_size_histogram": inherited["orbit_size_histogram"],
        "root_transport_sha256": inherited["transport_sha256"],
        "control_arrow_count": len(controls),
        "control_arrows_are_test_battery_not_group_order": True,
        "literal_precursor_states_transportable": True,
        "complete_threshold18_minima_transportable": True,
        "complete_radius11_closures_transportable": True,
        "partial_core_intervals_transportable": False,
        "canonical_core_ordinals_transportable_without_reranking": False,
        "dense_bitset_ids_transportable": False,
        "execution_counters_transportable": False,
    }


__all__ = [
    "PLAN12_CONTROL_ARROW_COUNT",
    "PLAN12_EXACT_EMPTY_LOWER_BOUND",
    "PLAN12_RESIDUAL_THRESHOLD",
    "LiteralPrecursorState",
    "Plan12TransportError",
    "TransportedPrecursorClosure",
    "TransportedPrecursorMinimum",
    "plan12_transport_control_arrows",
    "plan12_transport_control_report",
    "plan12_transport_report",
    "precursor_state_from_literal",
    "precursor_state_from_witness",
    "precursor_transport_control_state",
    "transport_complete_precursor_closure",
    "transport_minimum_precursor",
    "transport_precursor_state",
    "transport_precursor_witness",
]
