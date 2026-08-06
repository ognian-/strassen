#!/usr/bin/env python3
"""Exact audit of the plan-3 fixed-coset outer LP (Step 12).

The original proposed LP direction was unsound.  The corrected relaxation has
nonnegative (rationally relaxed) positive/negative character counts P_m,N_m,
their observed lower bounds, exact total/sign balance, and the Krawtchouk
transform a_w >= 0.  This file provides standalone exact verifiers for:

* primal feasible spectra;
* dual upper-bound certificates; and
* Farkas infeasibility certificates after adding L_r >= 1.

It validates the relaxation on all Step-11 toys, then gives an exact U2 primal
counter-witness with a_1 > 1.  Consequently this relaxation is underdetermined
for every r >= 2 and cannot reach the proposed r=7 headline.  The only bound it
certifies is the already-known nonzero-coset fact r >= 1.

No floating-point solver or external dependency is used.
"""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass, replace
from fractions import Fraction

from coset_macwilliams import (
    EXPECTED_SPARSE_NEGATIVE,
    EXPECTED_SPARSE_POSITIVE,
    build_toy_cases,
    krawtchouk,
    verify_toy_case,
)
from gadget_universe import build_universe


class CertificateError(RuntimeError):
    pass


def require(condition: bool, message: str) -> None:
    if not condition:
        raise CertificateError(message)


@dataclass(frozen=True)
class OuterProblem:
    length: int
    dual_dimension: int
    positive_lower: tuple[Fraction, ...]
    negative_lower: tuple[Fraction, ...]

    def __post_init__(self) -> None:
        require(self.length >= 1, "problem length must be positive")
        require(0 < self.dual_dimension <= self.length,
                "dual dimension must lie in 1..N")
        require(len(self.positive_lower) == self.length + 1 and
                len(self.negative_lower) == self.length + 1,
                "lower-bound vectors must have N+1 entries")
        require(all(value >= 0 for value in self.positive_lower + self.negative_lower),
                "observed character lower bounds must be nonnegative")


@dataclass(frozen=True)
class PrimalWitness:
    positive: tuple[Fraction, ...]
    negative: tuple[Fraction, ...]
    label: str = ""


@dataclass(frozen=True)
class PrimalVerification:
    enumerator: tuple[Fraction, ...]

    def low_mass(self, threshold: int) -> Fraction:
        return sum(self.enumerator[:threshold], Fraction(0))


def krawtchouk_row_recurrence(n: int, m: int) -> tuple[int, ...]:
    """All K_w(m), with exact divisibility checked at every recurrence step."""
    require(0 <= m <= n, "Krawtchouk input weight is outside 0..N")
    if n == 0:
        return (1,)
    values = [1, n - 2 * m]
    for w in range(1, n):
        numerator = (n - 2 * m) * values[w] - (n - w + 1) * values[w - 1]
        require(numerator % (w + 1) == 0,
                f"Krawtchouk recurrence lost integrality at w={w + 1}")
        values.append(numerator // (w + 1))
    return tuple(values)


def verify_krawtchouk_regressions() -> None:
    """Cross-check the recurrence against the independent binomial formula."""
    for n in range(1, 9):
        for m in range(n + 1):
            row = krawtchouk_row_recurrence(n, m)
            require(row == tuple(krawtchouk(n, w, m) for w in range(n + 1)),
                    f"Krawtchouk recurrence/binomial mismatch at N={n}, m={m}")


def verify_primal(problem: OuterProblem, witness: PrimalWitness) -> PrimalVerification:
    """Check every outer-relaxation constraint using exact rational arithmetic."""
    n, d = problem.length, problem.dual_dimension
    require(len(witness.positive) == n + 1 and len(witness.negative) == n + 1,
            f"{witness.label}: primal vectors must have N+1 entries")
    positive = tuple(Fraction(value) for value in witness.positive)
    negative = tuple(Fraction(value) for value in witness.negative)
    require(all(value >= 0 for value in positive + negative),
            f"{witness.label}: character counts must be nonnegative")
    require(all(positive[m] >= problem.positive_lower[m] for m in range(n + 1)),
            f"{witness.label}: a positive observed lower bound was violated")
    require(all(negative[m] >= problem.negative_lower[m] for m in range(n + 1)),
            f"{witness.label}: a negative observed lower bound was violated")
    require(positive[0] == 1 and negative[0] == 0,
            f"{witness.label}: zero-character normalization failed")
    require(sum(positive) + sum(negative) == 1 << d,
            f"{witness.label}: total character mass is not 2^d")
    differences = tuple(positive[m] - negative[m] for m in range(n + 1))
    require(sum(differences) == 0,
            f"{witness.label}: nonzero-coset sign balance/a_0=0 failed")

    nonzero_differences = [(m, value) for m, value in enumerate(differences) if value]
    rows = {m: krawtchouk_row_recurrence(n, m) for m, _ in nonzero_differences}
    denominator = 1 << d
    enumerator = tuple(
        sum(value * rows[m][w] for m, value in nonzero_differences) / denominator
        for w in range(n + 1)
    )
    require(all(value >= 0 for value in enumerator),
            f"{witness.label}: Krawtchouk transform has a negative coefficient")
    require(enumerator[0] == 0,
            f"{witness.label}: transformed a_0 is not zero")
    require(sum(enumerator) == 1 << (n - d),
            f"{witness.label}: transformed coset normalization failed")
    return PrimalVerification(enumerator)


def _zero_bounds(n: int) -> tuple[Fraction, ...]:
    return (Fraction(0),) * (n + 1)


def validate_on_step11_toys() -> tuple[tuple[str, int], ...]:
    """Show that every exact Step-11 toy spectrum lies in the relaxation."""
    gadgets, masks, _, naive, *_ = build_universe(2, cap=2)
    results = []
    for case in build_toy_cases(gadgets, masks, naive):
        fourier = verify_toy_case(case, masks)
        n, d = len(case.global_indices), fourier.dimension
        problem = OuterProblem(n, d, _zero_bounds(n), _zero_bounds(n))
        witness = PrimalWitness(
            tuple(Fraction(value) for value in fourier.positive_by_weight),
            tuple(Fraction(value) for value in fourier.negative_by_weight),
            f"toy:{case.name}",
        )
        verified = verify_primal(problem, witness)
        require(verified.enumerator == tuple(Fraction(value) for value in fourier.enumerator),
                f"{case.name}: outer verifier changed the exact toy enumerator")
        minimum = next(w for w, value in enumerate(verified.enumerator) if value)
        upper, farkas = trivial_r1_certificates(problem)
        require(verify_upper_certificate(problem, upper) == 0,
                f"{case.name}: universal r=1 upper certificate failed")
        require(verify_farkas_certificate(problem, farkas) == -1,
                f"{case.name}: universal r=1 Farkas certificate failed")
        require(1 <= minimum, f"{case.name}: certified r=1 is not sound")
        results.append((case.name, minimum))
    return tuple(results)


def aggregate_observed_bounds() -> tuple[Counter, Counter]:
    positive = Counter()
    negative = Counter()
    for q in (1, 2, 3):
        positive.update(EXPECTED_SPARSE_POSITIVE[q])
        negative.update(EXPECTED_SPARSE_NEGATIVE[q])
    return positive, negative


def build_u2_problem() -> OuterProblem:
    positive_observed, negative_observed = aggregate_observed_bounds()
    positive = [Fraction(0)] * 1001
    negative = [Fraction(0)] * 1001
    for m, value in positive_observed.items():
        positive[m] = Fraction(value)
    for m, value in negative_observed.items():
        negative[m] = Fraction(value)
    return OuterProblem(1000, 64, tuple(positive), tuple(negative))


@dataclass(frozen=True)
class U2CounterWitness:
    primal: PrimalWitness
    observed_padding: int
    paired_mass: int


def build_u2_counter_witness(problem: OuterProblem) -> U2CounterWitness:
    """Construct the exact m=150/850 primal witness from the reviewed derivation."""
    require(problem.length == 1000 and problem.dual_dimension == 64,
            "the closed-form counter-witness is specific to U2")
    positive = [Fraction(0)] * 1001
    negative = [Fraction(0)] * 1001
    observed_weights = {
        m for m in range(1001)
        if problem.positive_lower[m] or problem.negative_lower[m]
    }
    require(not observed_weights & {0, 150, 850, 1000},
            "reviewed witness support overlaps observed sparse weights")
    observed_padding = 0
    for m in observed_weights:
        padded = max(problem.positive_lower[m], problem.negative_lower[m])
        require(padded.denominator == 1, "observed bounds must be integral here")
        positive[m] = negative[m] = padded
        observed_padding += int(padded)

    paired_mass = (1 << 63) - 1 - observed_padding
    require(paired_mass > 0, "insufficient character mass for paired witness")
    positive[0] = 1
    negative[1000] = 1
    positive[150] = paired_mass
    negative[850] = paired_mass
    witness = PrimalWitness(tuple(positive), tuple(negative),
                            "U2:m150/850-underdetermination")
    return U2CounterWitness(witness, observed_padding, paired_mass)


# ------------------------------------------------------------------ dual/Farkas

SparseRow = dict[int, Fraction]


def _add_scaled(destination: SparseRow, row: SparseRow, scale: Fraction) -> None:
    for index, value in row.items():
        updated = destination.get(index, Fraction(0)) + scale * value
        if updated:
            destination[index] = updated
        elif index in destination:
            del destination[index]


def _equality(problem: OuterProblem, name: str) -> tuple[SparseRow, Fraction]:
    n, d = problem.length, problem.dual_dimension
    if name == "P0":
        return {0: Fraction(1)}, Fraction(1)
    if name == "N0":
        return {n + 1: Fraction(1)}, Fraction(0)
    if name == "total":
        return ({**{m: Fraction(1) for m in range(n + 1)},
                 **{n + 1 + m: Fraction(1) for m in range(n + 1)}},
                Fraction(1 << d))
    if name == "balance":
        return ({**{m: Fraction(1) for m in range(n + 1)},
                 **{n + 1 + m: Fraction(-1) for m in range(n + 1)}},
                Fraction(0))
    raise CertificateError(f"unknown equality constraint {name!r}")


def _objective_row(problem: OuterProblem, threshold: int) -> SparseRow:
    require(1 <= threshold <= problem.length + 1, "threshold is outside 1..N+1")
    n, d = problem.length, problem.dual_dimension
    denominator = 1 << d
    row: SparseRow = {}
    for m in range(n + 1):
        coefficient = Fraction(sum(krawtchouk(n, w, m) for w in range(threshold)),
                               denominator)
        if coefficient:
            row[m] = coefficient
            row[n + 1 + m] = -coefficient
    return row


def _inequality(problem: OuterProblem, name: str,
                threshold: int | None = None) -> tuple[SparseRow, Fraction]:
    n = problem.length
    if name.startswith("P_lb:"):
        m = int(name.split(":", 1)[1])
        require(0 <= m <= n, "P lower-bound index outside 0..N")
        return {m: Fraction(1)}, problem.positive_lower[m]
    if name.startswith("N_lb:"):
        m = int(name.split(":", 1)[1])
        require(0 <= m <= n, "N lower-bound index outside 0..N")
        return {n + 1 + m: Fraction(1)}, problem.negative_lower[m]
    if name.startswith("a:"):
        w = int(name.split(":", 1)[1])
        require(0 <= w <= n, "a_w index outside 0..N")
        denominator = 1 << problem.dual_dimension
        row = {}
        for m in range(n + 1):
            coefficient = Fraction(krawtchouk(n, w, m), denominator)
            if coefficient:
                row[m] = coefficient
                row[n + 1 + m] = -coefficient
        return row, Fraction(0)
    if name == "low_mass":
        require(threshold is not None, "low_mass needs a threshold")
        return _objective_row(problem, threshold), Fraction(1)
    raise CertificateError(f"unknown inequality constraint {name!r}")


@dataclass(frozen=True)
class UpperCertificate:
    threshold: int
    equality_multipliers: tuple[tuple[str, Fraction], ...]
    inequality_multipliers: tuple[tuple[str, Fraction], ...]
    claimed_upper: Fraction


@dataclass(frozen=True)
class FarkasCertificate:
    threshold: int
    equality_multipliers: tuple[tuple[str, Fraction], ...]
    inequality_multipliers: tuple[tuple[str, Fraction], ...]


def _combined_rows(problem: OuterProblem, equality_multipliers,
                   inequality_multipliers, threshold: int,
                   allow_low_mass: bool) -> tuple[SparseRow, Fraction]:
    row: SparseRow = {}
    constant = Fraction(0)
    for name, multiplier in equality_multipliers:
        constraint, rhs = _equality(problem, name)
        multiplier = Fraction(multiplier)
        _add_scaled(row, constraint, multiplier)
        constant += multiplier * rhs
    for name, multiplier in inequality_multipliers:
        require(allow_low_mass or name != "low_mass",
                "low_mass is only valid in a Farkas system")
        multiplier = Fraction(multiplier)
        require(multiplier <= 0, "Gx>=h upper/Farkas multipliers must be <=0")
        constraint, rhs = _inequality(problem, name, threshold)
        _add_scaled(row, constraint, multiplier)
        constant += multiplier * rhs
    return row, constant


def verify_upper_certificate(problem: OuterProblem,
                             certificate: UpperCertificate) -> Fraction:
    row, constant = _combined_rows(
        problem, certificate.equality_multipliers,
        certificate.inequality_multipliers, certificate.threshold, False)
    require(row == _objective_row(problem, certificate.threshold),
            "dual multipliers do not reconstruct the low-mass objective")
    require(constant == Fraction(certificate.claimed_upper),
            "dual constant does not equal the claimed upper bound")
    return constant


def verify_farkas_certificate(problem: OuterProblem,
                              certificate: FarkasCertificate) -> Fraction:
    row, constant = _combined_rows(
        problem, certificate.equality_multipliers,
        certificate.inequality_multipliers, certificate.threshold, True)
    require(not row, "Farkas multipliers do not cancel every variable")
    require(constant < 0, "Farkas constant must be strictly negative")
    return constant


def trivial_r1_certificates(problem: OuterProblem) -> tuple[UpperCertificate,
                                                              FarkasCertificate]:
    scale = Fraction(1, 1 << problem.dual_dimension)
    upper = UpperCertificate(1, (("balance", scale),), (), Fraction(0))
    farkas = FarkasCertificate(
        1, (("balance", scale),), (("low_mass", Fraction(-1)),))
    return upper, farkas


def expect_rejected(function, label: str) -> None:
    try:
        function()
    except CertificateError:
        return
    raise CertificateError(f"invalid {label} fixture was incorrectly accepted")


def run_verifier_regressions(problem: OuterProblem, counter: U2CounterWitness) -> None:
    upper, farkas = trivial_r1_certificates(problem)
    require(verify_upper_certificate(problem, upper) == 0,
            "valid r=1 upper certificate failed")
    require(verify_farkas_certificate(problem, farkas) == -1,
            "valid r=1 Farkas certificate failed")

    bad_positive = list(counter.primal.positive)
    observed_index = next(m for m, lower in enumerate(problem.positive_lower) if lower)
    bad_positive[observed_index] = problem.positive_lower[observed_index] - 1
    bad_primal = replace(counter.primal, positive=tuple(bad_positive), label="invalid-primal")
    expect_rejected(lambda: verify_primal(problem, bad_primal), "primal")

    bad_upper = replace(
        upper,
        equality_multipliers=(("balance", Fraction(2, 1 << problem.dual_dimension)),),
    )
    expect_rejected(lambda: verify_upper_certificate(problem, bad_upper), "dual")

    bad_farkas = replace(
        farkas,
        inequality_multipliers=(("low_mass", Fraction(-2)),),
    )
    expect_rejected(lambda: verify_farkas_certificate(problem, bad_farkas), "Farkas")


def main() -> None:
    print("--- Step 12: exact fixed-coset outer-LP audit ---")
    verify_krawtchouk_regressions()
    toys = validate_on_step11_toys()
    print("Step-11 exact spectra are feasible in the relaxation:")
    for name, minimum in toys:
        print(f"  {name:24s} exact minimum={minimum}: PASS")

    problem = build_u2_problem()
    counter = build_u2_counter_witness(problem)
    verified = verify_primal(problem, counter.primal)
    run_verifier_regressions(problem, counter)
    upper, farkas = trivial_r1_certificates(problem)
    r1_upper = verify_upper_certificate(problem, upper)
    verify_farkas_certificate(problem, farkas)

    a1 = verified.low_mass(2)
    l7 = verified.low_mass(7)
    require(r1_upper == 0 and a1 > 1 and l7 >= a1,
            "reviewed U2 threshold conclusions failed")
    positive_odd = [value for w, value in enumerate(verified.enumerator)
                    if w & 1 and value > 0]
    require(len(positive_odd) == 500 and
            all(value == 0 for w, value in enumerate(verified.enumerator) if not w & 1),
            "m=150/850 parity structure changed")

    print("\nU2 exact primal counter-witness:")
    print(f"  observed balanced padding H = {counter.observed_padding}")
    print(f"  paired mass M at +150/-850 = {counter.paired_mass}")
    print(f"  all 501 even a_w = 0; all 500 odd a_w > 0: PASS")
    print(f"  L_1 = {r1_upper}; L_2 = a_1 = {a1} (>1)")
    print(f"  floor(L_7) = {l7.numerator // l7.denominator}")
    print("  valid primal/dual/Farkas witnesses accepted; perturbed fixtures rejected: PASS")
    print("\nVERDICT [Comp; independent math + engineering reviews approved]:")
    print("  the corrected outer relaxation certifies only the trivial r=1 bound;")
    print("  its exact feasible counter-witness has L_r>=1 for every r>=2,")
    print("  so it is underdetermined at r=7. No numerical LP or U3 claim is warranted.")


if __name__ == "__main__":
    main()
