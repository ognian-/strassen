#!/usr/bin/env python3
"""Exact fixed-coset MacWilliams probes (plan-3, Step 11).

This module has two deliberately separate jobs:

1. Verify the fixed-affine-coset Fourier/MacWilliams identity coefficient by
   coefficient on three reachable U2 sub-universes with nontrivial kernels.
   The dual enumeration uses the distinct row code S^perp, not redundant
   ambient tensor-coordinate labels.
2. Scan the 43,744 nonzero tensor-coordinate inputs u of support at most three
   in the full U2 universe.  This is a PARTIAL input-support scan.  Its counts
   are lower bounds on complete positive/negative output-weight counts; they
   are not complete dual shells.

All arithmetic is integer-exact and uses only the Python standard library.
"""

from __future__ import annotations

import argparse
import itertools
from collections import Counter
from dataclasses import dataclass
from functools import lru_cache
from math import comb
from pathlib import Path

from gadget_universe import build_universe, load_syzygies, pop
from gadget_isotropy import get_u2_isotropy, permute_bits
from uniform_search import strassen_keys


DIM_T_U2 = 64
SPARSE_INPUT_COUNT = sum(comb(DIM_T_U2, q) for q in (1, 2, 3))


class VerificationError(RuntimeError):
    pass


def require(condition: bool, message: str) -> None:
    """An optimization-safe acceptance check (unlike a removable assert)."""
    if not condition:
        raise VerificationError(message)


def xor_selected(columns: list[int] | tuple[int, ...], selection: int) -> int:
    """XOR the columns selected by a bit-packed incidence vector."""
    syndrome = 0
    while selection:
        bit = selection & -selection
        syndrome ^= columns[bit.bit_length() - 1]
        selection ^= bit
    return syndrome


def echelon_basis(vectors) -> tuple[int, ...]:
    """Return a deterministic GF(2) basis of bit-packed row vectors."""
    pivots: dict[int, int] = {}
    for vector in vectors:
        value = vector
        while value:
            pivot = value.bit_length() - 1
            if pivot in pivots:
                value ^= pivots[pivot]
            else:
                pivots[pivot] = value
                break
    return tuple(pivots[p] for p in sorted(pivots, reverse=True))


def tensor_rows(columns: list[int] | tuple[int, ...], dim_t: int) -> tuple[int, ...]:
    """Rows of epsilon as bit-vectors on the supplied gadget columns."""
    rows = []
    for coordinate in range(dim_t):
        row = 0
        for j, column in enumerate(columns):
            if (column >> coordinate) & 1:
                row |= 1 << j
        rows.append(row)
    return tuple(rows)


def row_code_basis(columns: list[int] | tuple[int, ...], dim_t: int) -> tuple[int, ...]:
    """A basis of S^perp = im(epsilon*) on a restricted universe."""
    return echelon_basis(tensor_rows(columns, dim_t))


def span_words(basis: tuple[int, ...]):
    """Enumerate each word in the span exactly once."""
    words = [0]
    for vector in basis:
        words += [word ^ vector for word in words]
    return words


@lru_cache(maxsize=None)
def krawtchouk(n: int, w: int, m: int) -> int:
    """Binary Krawtchouk K_w(m), exactly as an integer."""
    lo = max(0, w - (n - m))
    hi = min(w, m)
    return sum((-1) ** j * comb(m, j) * comb(n - m, w - j)
               for j in range(lo, hi + 1))


def primal_coset_enumerator(columns: list[int], x0: int) -> tuple[int, ...]:
    """Brute-force the reachable affine coset epsilon(x)=epsilon(x0)."""
    n = len(columns)
    if n > 24:
        raise ValueError("toy primal enumeration is intentionally capped at 24 columns")
    target = xor_selected(columns, x0)
    counts = [0] * (n + 1)
    syndrome = 0
    previous_gray = 0
    for counter in range(1 << n):
        gray = counter ^ (counter >> 1)
        if counter:
            changed = gray ^ previous_gray
            syndrome ^= columns[changed.bit_length() - 1]
        if syndrome == target:
            counts[pop(gray)] += 1
        previous_gray = gray
    return tuple(counts)


@dataclass(frozen=True)
class FourierResult:
    enumerator: tuple[int, ...]
    dimension: int
    positive_by_weight: tuple[int, ...]
    negative_by_weight: tuple[int, ...]

    @property
    def positive_characters(self) -> int:
        return sum(self.positive_by_weight)

    @property
    def negative_characters(self) -> int:
        return sum(self.negative_by_weight)


def fourier_coset_enumerator(columns: list[int], x0: int,
                             dim_t: int) -> FourierResult:
    """Reconstruct the coset enumerator from all distinct row-code words."""
    n = len(columns)
    basis = row_code_basis(columns, dim_t)
    d = len(basis)
    words = span_words(basis)
    require(len(words) == 1 << d and len(set(words)) == len(words),
            "row-code enumeration contains redundant or missing characters")

    numerators = [0] * (n + 1)
    positive_by_weight = [0] * (n + 1)
    negative_by_weight = [0] * (n + 1)
    for row_word in words:
        sign = -1 if pop(x0 & row_word) & 1 else 1
        m = pop(row_word)
        if sign == 1:
            positive_by_weight[m] += 1
        else:
            negative_by_weight[m] += 1
        for w in range(n + 1):
            numerators[w] += sign * krawtchouk(n, w, m)

    denominator = 1 << d
    require(all(value % denominator == 0 for value in numerators),
            "Fourier numerators are not divisible by 2^d")
    enumerator = tuple(value // denominator for value in numerators)
    return FourierResult(enumerator, d, tuple(positive_by_weight),
                         tuple(negative_by_weight))


@dataclass(frozen=True)
class ToyCase:
    name: str
    global_indices: tuple[int, ...]
    x0: int
    expected_nonzero: tuple[tuple[int, int], ...]


def _named_gadget(gadget) -> tuple[frozenset[str], frozenset[str], frozenset[str]]:
    def side(form, letter):
        return frozenset(f"{letter}{i + 1}{j + 1}" for i, j in form)
    fa, fb, fc = gadget
    return side(fa, "A"), side(fb, "B"), side(fc, "C")


def build_toy_cases(gadgets, masks, naive) -> tuple[ToyCase, ...]:
    """Three deterministic reachable cases, each with kernel dimension one."""
    named_to_index = {_named_gadget(g): i for i, g in enumerate(gadgets)}
    strassen = tuple(named_to_index[key] for key in strassen_keys())
    naive_strassen = tuple(naive) + strassen

    syzygy_path = Path(__file__).with_name("u2_syzygies_w4.json")
    syzygies = load_syzygies(syzygy_path)
    weight3 = tuple(syzygies[3][0])
    weight4 = tuple(syzygies[4][0])

    cases = (
        ToyCase("naive-plus-Strassen", naive_strassen, (1 << len(naive)) - 1,
                ((7, 1), (8, 1))),
        ToyCase("weight-3-syzygy", weight3, 0b001, ((1, 1), (2, 1))),
        ToyCase("weight-4-syzygy", weight4, 0b0011, ((2, 2),)),
    )

    for case in cases:
        local_columns = [masks[j] for j in case.global_indices]
        require(xor_selected(local_columns, (1 << len(local_columns)) - 1) == 0,
                f"{case.name}: selected columns do not form the expected syzygy")
        require(xor_selected(local_columns, case.x0) != 0,
                f"{case.name}: target syndrome must be nonzero")
    return cases


def verify_toy_case(case: ToyCase, full_masks: list[int]) -> FourierResult:
    columns = [full_masks[j] for j in case.global_indices]
    primal = primal_coset_enumerator(columns, case.x0)
    fourier = fourier_coset_enumerator(columns, case.x0, DIM_T_U2)
    n = len(columns)
    require(fourier.dimension == n - 1,
            f"{case.name}: expected kernel dimension one")
    require(primal == fourier.enumerator,
            f"{case.name}: primal and Fourier coefficients differ")
    require(primal[0] == 0, f"{case.name}: nonzero coset has a_0 != 0")
    require(sum(primal) == 1 << (n - fourier.dimension),
            f"{case.name}: coset normalization failed")
    require(fourier.positive_characters == fourier.negative_characters ==
            (1 << (fourier.dimension - 1)),
            f"{case.name}: nontrivial character sign balance failed")
    require(fourier.positive_by_weight[0] == 1 and
            fourier.negative_by_weight[0] == 0,
            f"{case.name}: zero row-code character fixture failed")
    require(tuple((w, count) for w, count in enumerate(primal) if count) ==
            case.expected_nonzero,
            f"{case.name}: deterministic coefficient fixture changed")
    return fourier


@dataclass
class SparseScan:
    positive_by_input_weight: dict[int, Counter]
    negative_by_input_weight: dict[int, Counter]

    @property
    def total(self) -> int:
        return sum(sum(counter.values()) for counter in self.positive_by_input_weight.values()) + sum(
            sum(counter.values()) for counter in self.negative_by_input_weight.values())

    def observed_character_bounds(self) -> tuple[Counter, Counter]:
        """P_obs,N_obs lower bounds for the complete character counts."""
        positive = Counter()
        negative = Counter()
        for counter in self.positive_by_input_weight.values():
            positive.update(counter)
        for counter in self.negative_by_input_weight.values():
            negative.update(counter)
        return positive, negative


EXPECTED_SPARSE_POSITIVE = {
    1: Counter({64: 56}),
    2: Counter({96: 216, 120: 672, 126: 680}),
    3: Counter({
        96: 120, 136: 1128, 144: 2352, 154: 3576, 156: 3624,
        168: 816, 172: 1224, 174: 7344, 180: 7440, 186: 1664,
    }),
}
EXPECTED_SPARSE_NEGATIVE = {
    1: Counter({64: 8}),
    2: Counter({96: 72, 120: 192, 126: 184}),
    3: Counter({
        96: 72, 136: 600, 144: 1104, 154: 1608, 156: 1560,
        168: 336, 172: 504, 174: 3024, 180: 2928, 186: 640,
    }),
}


def scan_sparse_characters(columns: list[int], goal: int,
                           dim_t: int = DIM_T_U2) -> SparseScan:
    """Scan every nonzero tensor input of support <=3 (partial shells only)."""
    rows = tensor_rows(columns, dim_t)
    require(len(echelon_basis(rows)) == dim_t,
            "epsilon* must be injective for distinct sparse characters")
    positive = {q: Counter() for q in (1, 2, 3)}
    negative = {q: Counter() for q in (1, 2, 3)}

    for q in (1, 2, 3):
        for coordinates in itertools.combinations(range(dim_t), q):
            row_word = 0
            input_word = 0
            for coordinate in coordinates:
                row_word ^= rows[coordinate]
                input_word |= 1 << coordinate
            output_weight = pop(row_word)
            destination = negative if pop(input_word & goal) & 1 else positive
            destination[q][output_weight] += 1

    scan = SparseScan(positive, negative)
    require(scan.total == SPARSE_INPUT_COUNT,
            "sparse scan did not cover all 43,744 inputs")
    for q in (1, 2, 3):
        actual_total = sum(positive[q].values()) + sum(negative[q].values())
        require(actual_total == comb(dim_t, q),
                f"input-support-{q} scan has the wrong size")
        require(positive[q] == EXPECTED_SPARSE_POSITIVE[q],
                f"input-support-{q} positive fixture changed")
        require(negative[q] == EXPECTED_SPARSE_NEGATIVE[q],
                f"input-support-{q} negative fixture changed")
    return scan


def _row_word_from_input(rows: tuple[int, ...], input_word: int) -> int:
    row_word = 0
    value = input_word
    while value:
        bit = value & -value
        row_word ^= rows[bit.bit_length() - 1]
        value ^= bit
    return row_word


@dataclass(frozen=True)
class OrbitSummary:
    input_weight: int
    orbit_count: int
    point_count: int
    positive_orbits: int
    negative_orbits: int
    size_histogram: tuple[tuple[int, int], ...]
    strata: tuple[tuple[tuple[int, int, int], int], ...]


@dataclass(frozen=True)
class SparseOrbitProbe:
    group_order: int
    summaries: tuple[OrbitSummary, ...]

    @property
    def point_count(self) -> int:
        return sum(summary.point_count for summary in self.summaries)


def probe_sparse_isotropy_orbits(columns: list[int], goal: int,
                                 dim_t: int = DIM_T_U2) -> SparseOrbitProbe:
    """Compute exact G-orbits of the scanned inputs and verify invariance.

    The orbit probe organises only the support-<=3 input sample.  It does not
    turn those orbits into complete output-weight shells.
    """
    action = get_u2_isotropy()  # construction performs exact group/action checks
    require(action.order == 16, "unexpected goal-isotropy order")
    rows = tensor_rows(columns, dim_t)
    summaries = []

    for q in (1, 2, 3):
        input_words = [sum(1 << coordinate for coordinate in coordinates)
                       for coordinates in itertools.combinations(range(dim_t), q)]
        seen: set[int] = set()
        size_histogram = Counter()
        strata = Counter()
        positive_orbits = negative_orbits = 0

        for representative in input_words:
            if representative in seen:
                continue
            orbit = {
                permute_bits(representative, permutation)
                for permutation in action.tensor_permutations
            }
            require(all(pop(member) == q for member in orbit),
                    "isotropy action did not preserve input support")
            observations = set()
            for member in orbit:
                row_word = _row_word_from_input(rows, member)
                sign = -1 if pop(member & goal) & 1 else 1
                observations.add((pop(row_word), sign))
            require(len(observations) == 1,
                    "dual weight or goal sign is not constant on an isotropy orbit")
            output_weight, sign = observations.pop()
            orbit_size = len(orbit)
            require(action.order % orbit_size == 0,
                    "orbit size does not divide the group order")
            size_histogram[orbit_size] += 1
            strata[(output_weight, sign, orbit_size)] += 1
            if sign == 1:
                positive_orbits += 1
            else:
                negative_orbits += 1
            seen.update(orbit)

        require(len(seen) == comb(dim_t, q),
                f"input-support-{q} orbit partition is incomplete")
        require(sum(size * count for size, count in size_histogram.items()) == len(seen),
                f"input-support-{q} orbit-size accounting failed")
        summaries.append(OrbitSummary(
            input_weight=q,
            orbit_count=sum(size_histogram.values()),
            point_count=len(seen),
            positive_orbits=positive_orbits,
            negative_orbits=negative_orbits,
            size_histogram=tuple(sorted(size_histogram.items())),
            strata=tuple(sorted(strata.items())),
        ))

    probe = SparseOrbitProbe(action.order, tuple(summaries))
    require(probe.point_count == SPARSE_INPUT_COUNT,
            "orbit probe did not cover the full sparse-input sample")
    return probe


def print_toy_report(cases: tuple[ToyCase, ...], masks: list[int]) -> None:
    print("--- exact restricted-coset identities ---")
    for case in cases:
        result = verify_toy_case(case, masks)
        coefficients = ", ".join(
            f"a_{w}={count}" for w, count in enumerate(result.enumerator) if count)
        print(f"{case.name:24s} N={len(case.global_indices):2d} d={result.dimension:2d} "
              f"ker={len(case.global_indices) - result.dimension}: {coefficients}")
    print("all coefficients, a_0=0, character balance, and normalization: PASS")


def print_sparse_report(scan: SparseScan) -> None:
    print("\n--- U2 partial sparse-character scan (input support <= 3) ---")
    print("These rows are observed characters, NOT complete dual-weight shells.")
    print(f"{'|u|':>3} {'m(eps*u)':>9} {'positive':>10} {'negative':>10} {'signed':>10}")
    for q in (1, 2, 3):
        weights = sorted(set(scan.positive_by_input_weight[q]) |
                         set(scan.negative_by_input_weight[q]))
        for m in weights:
            p = scan.positive_by_input_weight[q][m]
            n = scan.negative_by_input_weight[q][m]
            print(f"{q:3d} {m:9d} {p:10d} {n:10d} {p - n:10d}")
    positive, negative = scan.observed_character_bounds()
    observed_minimum = min(set(positive) | set(negative))
    print(f"scanned characters: {scan.total} = C(64,1)+C(64,2)+C(64,3)")
    print("coordinate-support-one fixture: m=64, positive=56, negative=8, "
          "signed sum=48: PASS")
    print(f"dual-distance conclusion: d_perp <= {observed_minimum}; "
          "no lower bound or shell-completeness claim")


def print_orbit_report(probe: SparseOrbitProbe) -> None:
    print("\n--- goal-isotropy orbits inside the partial sparse-input scan ---")
    print("Orbit invariance organises the sample; it does NOT complete any dual shell.")
    print(f"verified group order: {probe.group_order}")
    print(f"{'|u|':>3} {'points':>8} {'orbits':>8} {'+ orbits':>9} {'- orbits':>9}  sizes")
    for summary in probe.summaries:
        sizes = ", ".join(f"{size}:{count}" for size, count in summary.size_histogram)
        print(f"{summary.input_weight:3d} {summary.point_count:8d} "
              f"{summary.orbit_count:8d} {summary.positive_orbits:9d} "
              f"{summary.negative_orbits:9d}  {sizes}")
    print("m(epsilon*u) and (-1)^(u.Phi) are constant on every computed orbit: PASS")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--self-test", action="store_true",
                        help="run exact toy tests but skip the full sparse scan")
    args = parser.parse_args()

    gadgets, masks, goal, naive, *_ = build_universe(2, cap=2)
    cases = build_toy_cases(gadgets, masks, naive)
    print_toy_report(cases, masks)
    if not args.self_test:
        scan = scan_sparse_characters(masks, goal)
        print_sparse_report(scan)
        probe = probe_sparse_isotropy_orbits(masks, goal)
        print_orbit_report(probe)


if __name__ == "__main__":
    main()
