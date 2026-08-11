"""Plan-7 conditional LP kill-switch.

The current outer relaxation is U2-specific.  Before any U3 port, Plan 7 asks
whether the exact underdetermination witness survives the proved cross-coset
palindromy constraint.  It does: its reconstructed coset enumerator is already
palindromic.  This module makes that check executable and stops the lane there.
"""

from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
from typing import Sequence

from delsarte_lp import (
    build_u2_counter_witness,
    build_u2_problem,
    verify_primal,
)
from u3_branch import stable_digest


@dataclass(frozen=True, slots=True)
class LPKillSwitchResult:
    witness_label: str
    length: int
    palindromy_verified: bool
    low_mass_r2_positive: bool
    low_mass_r2_numerator: int
    low_mass_r2_denominator: int
    witness_survives: bool
    lane_status: str
    u3_lp_constructed: bool

    @property
    def result_digest(self) -> str:
        return stable_digest(self.to_data(include_digest=False))

    def to_data(self, *, include_digest: bool = True) -> dict[str, object]:
        data: dict[str, object] = {
            "schema_version": 1,
            "kind": "plan7_lp_palindromy_kill_switch",
            "witness_label": self.witness_label,
            "length": self.length,
            "palindromy_verified": self.palindromy_verified,
            "low_mass_r2_positive": self.low_mass_r2_positive,
            "low_mass_r2": {
                "numerator": self.low_mass_r2_numerator,
                "denominator": self.low_mass_r2_denominator,
            },
            "counter_witness_survives_palindromy": self.witness_survives,
            "lane_status": self.lane_status,
            "u3_lp_constructed": self.u3_lp_constructed,
            "claim_scope": (
                "the existing U2 rational outer relaxation only; no clean-locus "
                "or U3 bound"
            ),
            "palindromy_constraint": "a_w_equals_a_length_minus_w_for_all_w",
            "arithmetic": "exact_rational",
        }
        if include_digest:
            data["result_sha256"] = self.result_digest
        return data


def verify_palindromic_enumerator(
    enumerator: Sequence[Fraction],
    length: int,
) -> None:
    """Check every exact cross-coset palindromy equality."""

    if (type(length) is not int or length < 0
            or len(enumerator) != length + 1):
        raise ValueError("palindromy check received the wrong enumerator length")
    values = tuple(Fraction(value) for value in enumerator)
    if any(values[weight] != values[length - weight]
           for weight in range(length + 1)):
        raise ValueError("coset enumerator violates exact palindromy")


def run_lp_kill_switch() -> LPKillSwitchResult:
    """Recheck the exact U2 counter-witness with explicit palindromy."""

    problem = build_u2_problem()
    counter = build_u2_counter_witness(problem)
    verified = verify_primal(problem, counter.primal)
    enumerator = verified.enumerator
    try:
        verify_palindromic_enumerator(enumerator, problem.length)
    except ValueError:
        palindromic = False
    else:
        palindromic = True
    exact_low_mass_r2 = verified.low_mass(2)
    low_mass_r2 = exact_low_mass_r2 >= 1
    survives = palindromic and low_mass_r2
    if not survives:
        # This branch is deliberately not an implicit invitation to construct
        # U3 machinery.  Plan 7 would next require a useful exact U2 dual bound.
        status = "counter_eliminated_requires_useful_exact_u2_bound_before_u3"
    else:
        status = "stopped_outer_relaxation_remains_underdetermined"
    return LPKillSwitchResult(
        counter.primal.label,
        problem.length,
        palindromic,
        low_mass_r2,
        exact_low_mass_r2.numerator,
        exact_low_mass_r2.denominator,
        survives,
        status,
        False,
    )


__all__ = [
    "LPKillSwitchResult", "run_lp_kill_switch", "verify_palindromic_enumerator",
]
