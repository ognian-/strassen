#!/usr/bin/env python3
"""Post-hit-only ``H_root`` gate for Plan 21.

The bounded constructor campaign must not spend symmetry authority on an
abstract or absorbed row.  This module therefore has a cheap, explicit
``not_run`` result and requires the caller to supply literal factor transport
and coordinate replay callbacks before a positive candidate can be
saturated.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Callable

from u3_branch import stable_digest


class Plan21OrbitError(ValueError):
    """A speculative or incompletely replayed orbit was requested."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise Plan21OrbitError(message)


def _valid_id(value: object) -> bool:
    return (
        type(value) is str and len(value) == 64
        and all(character in "0123456789abcdef" for character in value)
    )


@dataclass(frozen=True, slots=True)
class ConstructorOrbitImage:
    action_id: str
    source_candidate_id: str
    image_candidate_id: str
    source_future_id: str
    result_future_id: str
    replay_id: str

    def __post_init__(self) -> None:
        _require(all(_valid_id(row) for row in (
            self.action_id, self.source_candidate_id, self.image_candidate_id,
            self.source_future_id, self.result_future_id, self.replay_id,
        )), "constructor orbit image lost an exact binding")

    def to_data(self) -> dict[str, object]:
        return {
            "action_id": self.action_id,
            "source_candidate_id": self.source_candidate_id,
            "image_candidate_id": self.image_candidate_id,
            "source_future_id": self.source_future_id,
            "result_future_id": self.result_future_id,
            "replay_id": self.replay_id,
        }


@dataclass(frozen=True, slots=True)
class PostHitOrbitGate:
    status: str
    literal_representative_passed: bool
    h_root_order: int
    images: tuple[ConstructorOrbitImage, ...]
    orbit_size: int
    stabilizer_order: int
    gate_sha256: str = ""

    def __post_init__(self) -> None:
        _require(self.status in {
            "not_run_no_passing_constructor", "complete_literal_orbit",
        }, "post-hit orbit gate status is invalid")
        _require(type(self.literal_representative_passed) is bool
                 and type(self.h_root_order) is int
                 and type(self.orbit_size) is int
                 and type(self.stabilizer_order) is int,
                 "post-hit orbit counts are malformed")
        if self.status == "not_run_no_passing_constructor":
            _require(not self.literal_representative_passed
                     and self.h_root_order == 0 and not self.images
                     and self.orbit_size == self.stabilizer_order == 0,
                     "speculative symmetry work crossed the no-hit gate")
        else:
            _require(self.literal_representative_passed
                     and self.h_root_order == 6
                     and len(self.images) == 6
                     and 1 <= self.orbit_size <= 6
                     and self.stabilizer_order * self.orbit_size == 6,
                     "completed constructor orbit violates orbit-stabilizer")
        expected = stable_digest(self._payload())
        if self.gate_sha256 == "":
            object.__setattr__(self, "gate_sha256", expected)
        _require(self.gate_sha256 == expected,
                 "post-hit orbit gate digest is stale")

    def _payload(self) -> dict[str, object]:
        return {
            "schema": "plan21_post_hit_orbit_gate_v1",
            "status": self.status,
            "literal_representative_passed": self.literal_representative_passed,
            "h_root_order": self.h_root_order,
            "images": [row.to_data() for row in self.images],
            "orbit_size": self.orbit_size,
            "stabilizer_order": self.stabilizer_order,
        }

    def to_data(self) -> dict[str, object]:
        return {**self._payload(), "gate_sha256": self.gate_sha256}


def compile_post_hit_orbit(
    passing_effect: object | None = None, *,
    transform: Callable[[object, object], object] | None = None,
    replay: Callable[[object, object], ConstructorOrbitImage] | None = None,
) -> PostHitOrbitGate:
    """Saturate one passing literal effect, or report that no work was run.

    ``transform`` must act on the complete factors, owners, source and parse
    data.  ``replay`` must apply that transformed candidate in its transformed
    source and return a literal image row.  The callbacks keep this gate from
    inventing an action on a future candidate schema.
    """

    if passing_effect is None:
        return PostHitOrbitGate(
            "not_run_no_passing_constructor", False, 0, (), 0, 0,
        )
    _require(transform is not None and replay is not None,
             "a positive constructor needs literal transform and replay")
    _require(getattr(passing_effect, "strict_old_v_repair", False) is True,
             "H_root saturation requires one literal strict repair")

    from u3_plan17_orbits import derive_root_stabilizer, symmetry_id

    group = derive_root_stabilizer()
    _require(len(group) == 6, "derived H_root order changed")
    rows = []
    result_ids = set()
    for action in group:
        image = transform(passing_effect, action)
        row = replay(image, action)
        _require(type(row) is ConstructorOrbitImage
                 and row.action_id == symmetry_id(action),
                 "literal orbit replay returned the wrong action image")
        rows.append(row)
        result_ids.add((row.image_candidate_id, row.result_future_id))
    ordered = tuple(sorted(rows, key=lambda row: row.action_id))
    orbit_size = len(result_ids)
    _require(6 % orbit_size == 0,
             "literal constructor orbit size does not divide H_root")
    return PostHitOrbitGate(
        "complete_literal_orbit", True, 6, ordered,
        orbit_size, 6 // orbit_size,
    )


__all__ = [
    "ConstructorOrbitImage", "Plan21OrbitError", "PostHitOrbitGate",
    "compile_post_hit_orbit",
]
