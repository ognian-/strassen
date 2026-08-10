#!/usr/bin/env python3
"""Conservative incremental cell-closure oracle for U3 search domains.

Coverage is not closure.  The only stored closure proof is an empty
intersection between a cell's inverted candidate bitset and the current
active domain.  Clean-mode cap propagation is available only as an explicit
operation that first forbids every further touching candidate.
"""

from __future__ import annotations

from dataclasses import dataclass
from hashlib import sha256
from typing import Iterable, Sequence

from gadget_universe import build_universe
from u3_compiler import U3_CELL_COUNT, cell_to_columns, compile_columns, raw_dictionary


SEARCH_MODES = ("clean-complete", "gf2-complete", "clean-signable")


class U3ClosureError(ValueError):
    """Raised when an incremental domain or closure request is malformed."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise U3ClosureError(message)


def _indices_mask(indices: Iterable[int], candidate_count: int) -> int:
    output = 0
    for index in indices:
        _require(type(index) is int and 0 <= index < candidate_count,
                 "candidate index is outside the declared domain")
        bit = 1 << index
        _require(not (output & bit), "candidate domain contains a duplicate")
        output |= bit
    return output


def _mask_indices(mask: int) -> tuple[int, ...]:
    output: list[int] = []
    value = mask
    while value:
        bit = value & -value
        output.append(bit.bit_length() - 1)
        value ^= bit
    return tuple(output)


def _domain_digest(candidate_masks: Sequence[int], cell_count: int) -> str:
    """Bind a snapshot to one exact ordered candidate-mask domain."""

    width = (cell_count + 7) // 8
    digest = sha256()
    digest.update(b"U3-CLOSURE-DOMAIN-V1\0")
    digest.update(cell_count.to_bytes(4, "big"))
    digest.update(len(candidate_masks).to_bytes(8, "big"))
    for mask in candidate_masks:
        digest.update(mask.to_bytes(width, "big"))
    return digest.hexdigest()


@dataclass(frozen=True, slots=True)
class ClosureSnapshot:
    """Small immutable search-state view; inverted tables stay in the oracle."""

    mode: str
    domain_digest: str
    active_mask: int
    selected: tuple[int, ...]
    multiplicities: tuple[int, ...]


class ClosureOracle:
    """Incremental bitset oracle whose closure claims are sound by construction."""

    __slots__ = (
        "mode", "candidate_masks", "cell_count", "candidate_count", "touching",
        "domain_digest", "active_mask", "selected", "multiplicities", "clean_caps",
    )

    def __init__(
        self,
        *,
        mode: str,
        candidate_masks: tuple[int, ...],
        cell_count: int,
        touching: tuple[int, ...],
        active_mask: int,
        clean_caps: tuple[int, ...] | None,
    ) -> None:
        _require(mode in SEARCH_MODES, "unknown U3 search mode")
        _require(type(candidate_masks) is tuple
                 and all(type(mask) is int and 0 < mask < (1 << cell_count)
                         for mask in candidate_masks),
                 "candidate expansion masks are malformed")
        _require(type(cell_count) is int and cell_count > 0,
                 "cell count must be positive")
        _require(type(touching) is tuple and len(touching) == cell_count
                 and all(type(value) is int and value >= 0 for value in touching),
                 "inverted cell domains are malformed")
        candidate_count = len(candidate_masks)
        universe = (1 << candidate_count) - 1
        _require(type(active_mask) is int and 0 <= active_mask <= universe,
                 "active candidate mask is malformed")
        if clean_caps is not None:
            _require(type(clean_caps) is tuple and len(clean_caps) == cell_count
                     and all(type(cap) is int and cap >= 0 for cap in clean_caps),
                     "clean cell caps are malformed")
        _require(mode == "gf2-complete" or clean_caps is not None,
                 "clean modes require explicit cell caps")
        self.mode = mode
        self.candidate_masks = candidate_masks
        self.cell_count = cell_count
        self.candidate_count = candidate_count
        self.touching = touching
        self.domain_digest = _domain_digest(candidate_masks, cell_count)
        self.active_mask = active_mask
        self.selected: list[int] = []
        self.multiplicities = [0] * cell_count
        self.clean_caps = clean_caps

    @classmethod
    def from_masks(
        cls,
        candidate_masks: Sequence[int],
        *,
        cell_count: int,
        candidate_indices: Iterable[int] | None = None,
        mode: str = "gf2-complete",
        clean_caps: Sequence[int] | None = None,
    ) -> "ClosureOracle":
        """Build a generic exact inverted table, useful for U2 controls too."""

        masks = tuple(candidate_masks)
        _require(type(cell_count) is int and cell_count > 0,
                 "cell count must be positive")
        _require(all(type(mask) is int and 0 < mask < (1 << cell_count)
                     for mask in masks), "candidate mask exceeds the cell space")
        active = ((1 << len(masks)) - 1 if candidate_indices is None
                  else _indices_mask(candidate_indices, len(masks)))
        inverted = [0] * cell_count
        for index, mask in enumerate(masks):
            value = mask
            while value:
                bit = value & -value
                inverted[bit.bit_length() - 1] |= 1 << index
                value ^= bit
        caps = None if clean_caps is None else tuple(clean_caps)
        return cls(
            mode=mode,
            candidate_masks=masks,
            cell_count=cell_count,
            touching=tuple(inverted),
            active_mask=active,
            clean_caps=caps,
        )

    @classmethod
    def from_indices(
        cls,
        candidate_indices: Iterable[int] | None = None,
        *,
        mode: str = "gf2-complete",
    ) -> "ClosureOracle":
        """Build the canonical U3 oracle over a full or explicitly bounded domain."""

        records = compile_columns()
        active = ((1 << len(records)) - 1 if candidate_indices is None
                  else _indices_mask(candidate_indices, len(records)))
        goal = raw_dictionary()[2]
        caps = None if mode == "gf2-complete" else tuple(
            1 if (goal >> cell) & 1 else 2 for cell in range(U3_CELL_COUNT)
        )
        return cls(
            mode=mode,
            candidate_masks=tuple(record.expansion_mask for record in records),
            cell_count=U3_CELL_COUNT,
            touching=cell_to_columns(),
            active_mask=active,
            clean_caps=caps,
        )

    def clone(self) -> "ClosureOracle":
        output = ClosureOracle(
            mode=self.mode,
            candidate_masks=self.candidate_masks,
            cell_count=self.cell_count,
            touching=self.touching,
            active_mask=self.active_mask,
            clean_caps=self.clean_caps,
        )
        output.selected = list(self.selected)
        output.multiplicities = list(self.multiplicities)
        return output

    def snapshot(self) -> ClosureSnapshot:
        return ClosureSnapshot(
            self.mode, self.domain_digest, self.active_mask, tuple(self.selected),
            tuple(self.multiplicities),
        )

    def restore(self, snapshot: ClosureSnapshot) -> None:
        _require(type(snapshot) is ClosureSnapshot and snapshot.mode == self.mode
                 and snapshot.domain_digest == self.domain_digest,
                 "closure snapshot belongs to a different mode or domain")
        _require(0 <= snapshot.active_mask < (1 << self.candidate_count)
                 and all(0 <= index < self.candidate_count
                         for index in snapshot.selected)
                 and len(set(snapshot.selected)) == len(snapshot.selected)
                 and len(snapshot.multiplicities) == self.cell_count
                 and all(type(value) is int and value >= 0
                         for value in snapshot.multiplicities),
                 "closure snapshot is malformed")
        selected_mask = _indices_mask(snapshot.selected, self.candidate_count)
        _require(not (selected_mask & snapshot.active_mask),
                 "closure snapshot keeps a selected candidate active")
        recomputed = [0] * self.cell_count
        for index in snapshot.selected:
            value = self.candidate_masks[index]
            while value:
                bit = value & -value
                recomputed[bit.bit_length() - 1] += 1
                value ^= bit
        _require(tuple(recomputed) == snapshot.multiplicities,
                 "closure snapshot multiplicities do not match its selected word")
        self.active_mask = snapshot.active_mask
        self.selected = list(snapshot.selected)
        self.multiplicities = list(snapshot.multiplicities)

    @property
    def active_count(self) -> int:
        return self.active_mask.bit_count()

    def active_indices(self) -> tuple[int, ...]:
        return _mask_indices(self.active_mask)

    def active_touch_mask(self, cell: int) -> int:
        _require(type(cell) is int and 0 <= cell < self.cell_count,
                 "cell is outside the closure space")
        return self.touching[cell] & self.active_mask

    def active_candidates_touching(self, cell: int) -> tuple[int, ...]:
        return _mask_indices(self.active_touch_mask(cell))

    def is_closed(self, cell: int) -> bool:
        """Return true exactly when no active candidate can still touch ``cell``."""

        return self.active_touch_mask(cell) == 0

    def closed_cells(self) -> tuple[int, ...]:
        return tuple(cell for cell in range(self.cell_count) if self.is_closed(cell))

    def forbid(self, candidate_indices: Iterable[int]) -> None:
        """Explicitly remove candidates from the active domain."""

        forbidden = _indices_mask(candidate_indices, self.candidate_count)
        self.active_mask &= ~forbidden

    def restrict(self, candidate_indices: Iterable[int]) -> None:
        """Intersect the active domain with an independently justified family."""

        retained = _indices_mask(candidate_indices, self.candidate_count)
        self.active_mask &= retained

    def forbid_touching(self, cells: Iterable[int]) -> None:
        """Explicitly forbid every active candidate touching any supplied cell."""

        forbidden = 0
        for cell in cells:
            _require(type(cell) is int and 0 <= cell < self.cell_count,
                     "cell is outside the closure space")
            forbidden |= self.touching[cell]
        self.active_mask &= ~forbidden

    def select(self, candidate_index: int, *, enforce_clean_caps: bool = False) -> None:
        """Commit one candidate and optionally perform explicit clean-cap forbidding.

        Merely reaching multiplicity two never closes a cell.  When
        ``enforce_clean_caps`` is true in a clean mode, every further candidate
        touching a saturated cell is first removed from the active domain; only
        the resulting empty intersection can make the cell closed.
        """

        _require(type(candidate_index) is int
                 and 0 <= candidate_index < self.candidate_count,
                 "selected candidate is outside the declared domain")
        bit = 1 << candidate_index
        _require(self.active_mask & bit, "selected candidate is not active")
        _require(candidate_index not in self.selected,
                 "candidate was already selected")
        if enforce_clean_caps:
            _require(self.mode in ("clean-complete", "clean-signable")
                     and self.clean_caps is not None,
                     "clean-cap propagation is unavailable in gf2-complete mode")
        touched: list[int] = []
        value = self.candidate_masks[candidate_index]
        while value:
            cell_bit = value & -value
            touched.append(cell_bit.bit_length() - 1)
            value ^= cell_bit
        if enforce_clean_caps:
            _require(all(self.multiplicities[cell] + 1
                         <= self.clean_caps[cell]  # type: ignore[index]
                         for cell in touched),
                     "selection violates an explicitly enforced clean cap")

        self.active_mask ^= bit
        self.selected.append(candidate_index)
        saturated: list[int] = []
        for cell in touched:
            self.multiplicities[cell] += 1
            if (enforce_clean_caps
                    and self.multiplicities[cell]
                    == self.clean_caps[cell]):  # type: ignore[index]
                saturated.append(cell)
        if saturated:
            self.forbid_touching(saturated)

    def assert_sound(self) -> None:
        """Compare every closure answer with direct active-mask recomputation."""

        active = self.active_indices()
        selected_mask = _indices_mask(self.selected, self.candidate_count)
        _require(not (selected_mask & self.active_mask),
                 "closure state keeps a selected candidate active")
        recomputed = [0] * self.cell_count
        for index in self.selected:
            value = self.candidate_masks[index]
            while value:
                bit = value & -value
                recomputed[bit.bit_length() - 1] += 1
                value ^= bit
        _require(recomputed == self.multiplicities,
                 "closure multiplicities do not match the selected word")
        for cell in range(self.cell_count):
            brute_open = any((self.candidate_masks[index] >> cell) & 1
                             for index in active)
            _require(self.is_closed(cell) == (not brute_open),
                     "closure oracle disagrees with brute-force recomputation")


def _coverage_without_closure_control(masks: Sequence[int], cell_count: int) -> bool:
    by_cell: list[list[int]] = [[] for _ in range(cell_count)]
    for candidate, mask in enumerate(masks):
        value = mask
        while value:
            bit = value & -value
            by_cell[bit.bit_length() - 1].append(candidate)
            value ^= bit
    cell, touching = next((cell, indices) for cell, indices in enumerate(by_cell)
                          if len(indices) >= 3)
    selected = touching[:2]
    oracle = ClosureOracle.from_masks(
        masks, cell_count=cell_count, mode="gf2-complete"
    )
    oracle.select(selected[0])
    oracle.select(selected[1])
    _require(oracle.multiplicities[cell] == 2,
             "coverage-two control did not reach multiplicity two")
    _require(not oracle.is_closed(cell)
             and oracle.active_candidates_touching(cell),
             "coverage two was incorrectly treated as closure")
    oracle.assert_sound()
    return True


def bounded_soundness_check() -> dict[str, object]:
    """Replay deterministic U2 and bounded-U3 direct-recomputation controls."""

    _, u2_masks, _, _, *_ = build_universe(2, cap=2)
    u2 = ClosureOracle.from_masks(u2_masks, cell_count=64, mode="gf2-complete")
    u2.assert_sound()
    u2_stages = 1
    # All 1,000 removals are exercised; direct comparison is batched to keep
    # this a proportional development check rather than a benchmark artifact.
    for start in range(0, len(u2_masks), 100):
        u2.forbid(range(start, min(start + 100, len(u2_masks))))
        u2.assert_sound()
        u2_stages += 1
    _require(u2.active_count == 0 and len(u2.closed_cells()) == 64,
             "exhausted U2 domain did not close every cell")

    records = compile_columns()
    bounded_indices = tuple(range(257)) + tuple(range(90_868, 91_125))
    u3 = ClosureOracle.from_indices(bounded_indices, mode="gf2-complete")
    u3.assert_sound()
    u3_stages = 1
    for batch in (bounded_indices[::3], bounded_indices[1::3], bounded_indices[2::6]):
        u3.forbid(batch)
        u3.assert_sound()
        u3_stages += 1
    _require(_coverage_without_closure_control(u2_masks, 64),
             "coverage-two soundness control failed")
    return {
        "schema": "U3-CLOSURE-BOUNDED-CONTROLS-V1",
        "u2_candidate_count": len(u2_masks),
        "u2_direct_recomputation_stages": u2_stages,
        "u3_bounded_candidate_count": len(bounded_indices),
        "u3_direct_recomputation_stages": u3_stages,
        "coverage_two_is_not_closure": True,
        "closure_rule": "cell-touching-candidates intersect active-domain is empty",
        "sound_on_declared_controls": True,
    }


__all__ = [
    "ClosureOracle", "ClosureSnapshot", "SEARCH_MODES", "U3ClosureError",
    "bounded_soundness_check",
]
