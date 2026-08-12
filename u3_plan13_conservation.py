"""Exact family and projection conservation for Plan 13.

This module deliberately contains no full-mask search.  It independently
enumerates the nonnegative solutions of the six-port parity equation at
``h=8`` and re-aggregates the already verified Plan-10 projection rows.  The
large projected populations are role/profile conservation checks only; they
are never support counts or existence priors.
"""

from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache
from itertools import product

from u3_branch import stable_digest
from u3_h8_projection import (
    EXPECTED_H8_AGGREGATES,
    EXPECTED_H8_INVENTORY_SHA256,
    EXPECTED_H8_REPEATED_BY_BOUNDARY_AND_SPECIAL_PROFILE,
    EXPECTED_H8_REPEATED_BY_BOUNDARY_ORDINAL,
    EXPECTED_H8_SPECIAL_PROFILE_SHA256,
    FLEXIBLE_FACTOR_H8,
    REPEATED_PORT_SPECIAL_PROFILE_COMPOSITIONS,
    all_root_h8_inventories,
    h8_projection_report,
)


PLAN13_PROJECTED_REPEATED_PORT_POPULATION = 586_040_942_026_368
PLAN13_PROJECTED_WITH_FLEXIBLE_POPULATION = 5_723_056_074_476_250_000_000


class Plan13ConservationError(ValueError):
    """A parity mode or inherited projection identity failed to replay."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise Plan13ConservationError(message)


def _sum_vectors(rows: tuple[tuple[int, ...], ...], width: int) -> tuple[int, ...]:
    _require(all(len(row) == width for row in rows),
             "projection rows have inconsistent widths")
    return tuple(sum(row[index] for row in rows) for index in range(width))


def parity_h8_modes() -> tuple[tuple[int, tuple[int, ...]], ...]:
    """Enumerate every solution of ``8=6+z0+2*sum(e_p)``.

    A returned row is ``(z0, (e_0,...,e_5))``.  The bounds below are derived
    from the residual budget two rather than from the expected answer.
    """

    rows = []
    for zero_port_count in range(3):
        for excesses in product(range(2), repeat=6):
            if 6 + zero_port_count + 2 * sum(excesses) == 8:
                rows.append((zero_port_count, tuple(excesses)))
    return tuple(sorted(rows))


def parity_inventory_report() -> dict[str, object]:
    rows = parity_h8_modes()
    two_buffer = tuple(row for row in rows if row[0] == 2)
    repeated = tuple(row for row in rows if row[0] == 0)
    _require(
        two_buffer == ((2, (0, 0, 0, 0, 0, 0)),)
        and repeated == tuple(sorted(
            (0, tuple(int(index == port) for index in range(6)))
            for port in range(6)
        ))
        and len(rows) == 7,
        "h=8 parity inventory is not exactly two-buffer plus repeated-port",
    )
    payload: dict[str, object] = {
        "kind": "plan13_h8_parity_inventory_v1",
        "equation": "8=6+z0+2*sum(e_p)",
        "solutions": [
            {"zero_port_count": zero, "excess_by_port": list(excess)}
            for zero, excess in rows
        ],
        "mode_count": 2,
        "two_buffer_solution_count": len(two_buffer),
        "repeated_port_oriented_solution_count": len(repeated),
        "two_buffer_status": "closed_by_plan12",
        "active_mode": "repeated_port",
        "complete": True,
    }
    payload["parity_sha256"] = stable_digest(payload)
    return payload


@dataclass(frozen=True, slots=True)
class Plan13ConservationReport:
    """Strict all-root projection replay, with all count units named."""

    repeated_port_by_nu222: tuple[int, ...]
    repeated_port_by_boundary_ordinal_and_nu222: tuple[tuple[int, ...], ...]
    triple_profile_compositions: tuple[tuple[int, ...], ...]
    repeated_port_by_boundary_ordinal_and_triple_profile: tuple[
        tuple[int, ...], ...
    ]
    root_rows_sha256: str
    special_profile_rows_sha256: str

    def __post_init__(self) -> None:
        _require(
            len(self.repeated_port_by_nu222) == 9
            and len(self.repeated_port_by_boundary_ordinal_and_nu222) == 6
            and all(len(row) == 9 for row in
                    self.repeated_port_by_boundary_ordinal_and_nu222)
            and len(self.triple_profile_compositions) == 20
            and all(len(row) == 4 and sum(row) == 3
                    for row in self.triple_profile_compositions)
            and len(self.repeated_port_by_boundary_ordinal_and_triple_profile)
            == 6
            and all(len(row) == 20 for row in
                    self.repeated_port_by_boundary_ordinal_and_triple_profile),
            "Plan-13 projection marginal dimensions changed",
        )
        _require(
            _sum_vectors(
                self.repeated_port_by_boundary_ordinal_and_nu222, 9,
            ) == self.repeated_port_by_nu222
            and all(
                sum(profile_row) == sum(nu_row)
                for profile_row, nu_row in zip(
                    self.repeated_port_by_boundary_ordinal_and_triple_profile,
                    self.repeated_port_by_boundary_ordinal_and_nu222,
                )
            ),
            "Plan-13 physical/profile marginals do not conserve totals",
        )
        _require(
            self.repeated_port_by_nu222
            == tuple(EXPECTED_H8_AGGREGATES["repeated_port_by_nu222"])
            and self.repeated_port_by_boundary_ordinal_and_nu222
            == EXPECTED_H8_REPEATED_BY_BOUNDARY_ORDINAL
            and self.repeated_port_by_boundary_ordinal_and_triple_profile
            == EXPECTED_H8_REPEATED_BY_BOUNDARY_AND_SPECIAL_PROFILE
            and self.triple_profile_compositions
            == REPEATED_PORT_SPECIAL_PROFILE_COMPOSITIONS
            and self.root_rows_sha256 == EXPECTED_H8_INVENTORY_SHA256
            and self.special_profile_rows_sha256
            == EXPECTED_H8_SPECIAL_PROFILE_SHA256,
            "Plan-13 inherited Plan-10 projection binding changed",
        )
        _require(
            self.projected_repeated_port_population
            == PLAN13_PROJECTED_REPEATED_PORT_POPULATION
            and self.projected_with_flexible_population
            == PLAN13_PROJECTED_WITH_FLEXIBLE_POPULATION,
            "Plan-13 projected population constants changed",
        )

    @property
    def projected_repeated_port_population(self) -> int:
        return sum(self.repeated_port_by_nu222)

    @property
    def projected_with_flexible_population(self) -> int:
        return self.projected_repeated_port_population * FLEXIBLE_FACTOR_H8

    @property
    def report_sha256(self) -> str:
        return stable_digest(self.to_data())

    def to_data(self) -> dict[str, object]:
        return {
            "kind": "plan13_repeated_port_projection_conservation_v1",
            "population_unit": "projected_role_profile_assignments",
            "support_count": None,
            "repeated_port_by_nu222": list(self.repeated_port_by_nu222),
            "repeated_port_by_boundary_ordinal_and_nu222": [
                list(row)
                for row in self.repeated_port_by_boundary_ordinal_and_nu222
            ],
            "triple_profile_compositions": [
                list(row) for row in self.triple_profile_compositions
            ],
            "repeated_port_by_boundary_ordinal_and_triple_profile": [
                list(row)
                for row in
                self.repeated_port_by_boundary_ordinal_and_triple_profile
            ],
            "projected_repeated_port_population": (
                self.projected_repeated_port_population
            ),
            "flexible_factor": FLEXIBLE_FACTOR_H8,
            "projected_with_flexible_population": (
                self.projected_with_flexible_population
            ),
            "root_rows_sha256": self.root_rows_sha256,
            "special_profile_rows_sha256": self.special_profile_rows_sha256,
            "projection_is_support_evidence": False,
            "complete": True,
        }


@lru_cache(maxsize=1)
def repeated_port_conservation_report() -> Plan13ConservationReport:
    """Re-aggregate literal Plan-10 rows and compare its public report."""

    rows = all_root_h8_inventories()
    _require(len(rows) == 7_633
             and tuple(row.root_ordinal for row in rows) == tuple(range(7_633)),
             "Plan-10 projection rows no longer cover all roots in order")
    by_port_nu = tuple(
        tuple(sum(row.modes.repeated_port_by_port_and_nu222[port][nu]
                  for row in rows) for nu in range(9))
        for port in range(6)
    )
    by_nu = _sum_vectors(by_port_nu, 9)
    by_port_profile = tuple(
        tuple(sum(
            row.special_profiles
            .repeated_port_by_port_and_triple_profile_multiset[port][profile]
            for row in rows
        ) for profile in range(20))
        for port in range(6)
    )
    inherited = h8_projection_report()
    _require(
        tuple(inherited["repeated_port_by_nu222"]) == by_nu
        and tuple(tuple(row) for row in
                  inherited["repeated_port_by_boundary_ordinal_and_nu222"])
        == by_port_nu
        and tuple(tuple(row) for row in inherited[
            "repeated_port_by_boundary_ordinal_and_triple_profile_multiset"
        ]) == by_port_profile,
        "independent row aggregation and Plan-10 public report disagree",
    )
    return Plan13ConservationReport(
        by_nu,
        by_port_nu,
        REPEATED_PORT_SPECIAL_PROFILE_COMPOSITIONS,
        by_port_profile,
        inherited["root_rows_sha256"],
        inherited["special_profile_rows_sha256"],
    )


def plan13_conservation_report() -> dict[str, object]:
    parity = parity_inventory_report()
    projection = repeated_port_conservation_report()
    payload: dict[str, object] = {
        "kind": "plan13_conservation_v1",
        "parity": parity,
        "projection": projection.to_data(),
        "full_mask_search_launched": False,
        "complete": True,
    }
    payload["conservation_sha256"] = stable_digest(payload)
    return payload


__all__ = [
    "PLAN13_PROJECTED_REPEATED_PORT_POPULATION",
    "PLAN13_PROJECTED_WITH_FLEXIBLE_POPULATION",
    "Plan13ConservationError", "Plan13ConservationReport",
    "parity_h8_modes", "parity_inventory_report",
    "plan13_conservation_report", "repeated_port_conservation_report",
]
