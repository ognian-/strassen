"""Independent augmentation conservation for Plan 11's ``C x Z`` factors.

The support solver keeps full 729-bit masks.  This module deliberately forgets
those masks and contracts only the exact role/profile augmentation, giving a
second route to the projected Plan-10 ``h=8`` inventory:

* a literal route composes :class:`J1M6Problem` one-port domains with all 78
  root-local :class:`BufferPairFactor` objects; and
* an all-root route contracts projected literal count rows on the 653 exact
  fixed-anchor orbit leaders and transports profile labels to all 7,633 roots.

Neither route reads the frozen output vector while computing a coefficient.
The constants are used only as terminal regressions.
"""

from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import dataclass
from functools import lru_cache
from itertools import combinations

from u3_anchor import AnchoredRoot, anchored_roots
from u3_branch import stable_digest
from u3_h8_projection import (
    EXPECTED_H8_AGGREGATES,
    EXPECTED_H8_TWO_BUFFER_BY_SPECIAL_PROFILE,
    SPECIAL_PROFILES,
    TWO_BUFFER_SPECIAL_PROFILE_COMPOSITIONS,
)
from u3_j1m6 import J1M6Problem, problem_from_root, transversal_count
from u3_j1m7_buffers import root_buffer_catalog
from u3_j1m8_factors import PROFILE_ORDER, buffer_pair_factor
from u3_margin_core import RootPortSpectrum, root_port_spectrum, widened_margin_domains
from u3_plan10_transport import (
    EXPECTED_ORBIT_COUNT,
    RootTransport,
    anchor_root_transports,
)


EXPECTED_PROJECTED_SIGNATURE_COUNT = 241
EXPECTED_CZ_TOTAL = 14_246_757_470_904_831_744
DEFAULT_LITERAL_CONTROL_ROOTS = (0, 300)


class Plan11ConservationError(ValueError):
    """A literal factor binding or exact augmentation identity failed."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise Plan11ConservationError(message)


def _sum_vectors(rows: tuple[tuple[int, ...], ...], width: int) -> tuple[int, ...]:
    output = [0] * width
    for row in rows:
        _require(len(row) == width, "conservation vector width changed")
        for index, value in enumerate(row):
            output[index] += value
    return tuple(output)


@dataclass(frozen=True, slots=True)
class RootCZConservation:
    """One exact root-local two-buffer augmentation row."""

    root_ordinal: int
    source: str
    problem_sha256: str
    core_state_count: int
    core_population: int
    pair_factor_query_count: int
    two_buffer_by_nu222: tuple[int, ...]
    two_buffer_by_zero_profile_multiset: tuple[int, ...]

    def __post_init__(self) -> None:
        _require(type(self.root_ordinal) is int
                 and 0 <= self.root_ordinal < 7_633,
                 "conservation root ordinal is malformed")
        _require(self.source in {"literal_C_times_Z", "projected_signature"},
                 "conservation source is unknown")
        _require(type(self.problem_sha256) is str
                 and len(self.problem_sha256) == 64,
                 "conservation problem digest is malformed")
        _require(all(type(value) is int and value > 0 for value in (
            self.core_state_count, self.core_population,
            self.pair_factor_query_count,
        )), "conservation counters are malformed")
        _require(len(self.two_buffer_by_nu222) == 9
                 and len(self.two_buffer_by_zero_profile_multiset) == 10
                 and all(type(value) is int and value >= 0
                         for value in self.two_buffer_by_nu222
                         + self.two_buffer_by_zero_profile_multiset)
                 and sum(self.two_buffer_by_nu222)
                 == sum(self.two_buffer_by_zero_profile_multiset),
                 "conservation marginals do not close")

    @property
    def total(self) -> int:
        return sum(self.two_buffer_by_nu222)

    def to_data(self) -> dict[str, object]:
        return {
            "root_ordinal": self.root_ordinal,
            "source": self.source,
            "problem_sha256": self.problem_sha256,
            "core_state_count": self.core_state_count,
            "core_population": self.core_population,
            "pair_factor_query_count": self.pair_factor_query_count,
            "two_buffer_by_nu222": list(self.two_buffer_by_nu222),
            "two_buffer_profile_compositions": [
                list(row) for row in TWO_BUFFER_SPECIAL_PROFILE_COMPOSITIONS
            ],
            "two_buffer_by_zero_profile_multiset": list(
                self.two_buffer_by_zero_profile_multiset
            ),
            "total": self.total,
        }


def _canonical_problem(root_or_ordinal: int | AnchoredRoot) -> J1M6Problem:
    if type(root_or_ordinal) is int:
        _require(0 <= root_or_ordinal < len(anchored_roots()),
                 "conservation root ordinal is outside the atlas")
        root = anchored_roots()[root_or_ordinal]
    else:
        _require(type(root_or_ordinal) is AnchoredRoot,
                 "conservation needs a root ordinal or anchored root")
        root = anchored_roots()[root_or_ordinal.ordinal]
        _require(root == root_or_ordinal,
                 "conservation rejected a forged anchored root")
    return problem_from_root(root)


def _verify_literal_partition(problem: J1M6Problem) -> str:
    """Bind J1M6's C domains to the same zero/one literal catalog as Z."""

    catalog = root_buffer_catalog(problem.root_ordinal)
    _require(catalog.unmatched_goals == problem.unmatched_goals,
             "C/Z compilers disagree on the thirteen goal domains")
    core_rows = {
        (domain.port_cell, option.goal, option.column, option.profile,
         option.junk_mask, option.off_port_mask)
        for domain in problem.port_domains for option in domain.options
    }
    catalog_rows = {
        (choice.boundary_cell, choice.goal, choice.column, choice.profile,
         choice.junk_mask, choice.junk_mask ^ (1 << choice.boundary_cell))
        for choice in catalog.one_port_choices
    }
    _require(core_rows == catalog_rows,
             "C one-port choices differ from the literal C/Z partition")
    return catalog.literal_catalog_sha256


@lru_cache(maxsize=8)
def literal_root_cz_conservation(root_ordinal: int) -> RootCZConservation:
    """Compose exact C states with all compatible literal Z pair factors."""

    problem = _canonical_problem(root_ordinal)
    catalog_sha256 = _verify_literal_partition(problem)
    goal_ordinal = {
        goal: index for index, goal in enumerate(problem.unmatched_goals)
    }

    # Aggregate concrete C choices only by used-goal mask and nu_222.  Every
    # option count is still literal; the DP merely avoids enumerating the
    # 31-million-to-billion six-port Cartesian populations.
    states: dict[tuple[int, int], int] = {(0, 0): 1}
    for domain in problem.port_domains:
        options = Counter(
            (goal_ordinal[option.goal], int(option.profile == "222"))
            for option in domain.options
        )
        output: dict[tuple[int, int], int] = defaultdict(int)
        for (used, nu_c), population in states.items():
            for (goal, is_222), count in options.items():
                bit = 1 << goal
                if not used & bit:
                    output[(used | bit, nu_c + is_222)] += population * count
        states = dict(output)
    core_population = sum(states.values())
    _require(core_population == transversal_count(problem),
             "aggregated C states lost a concrete six-port transversal")

    by_nu = [0] * 9
    by_profile: Counter[tuple[int, int, int, int]] = Counter()
    factor_queries = 0
    for (used, nu_c), core_count in states.items():
        unused = tuple(
            goal for goal in problem.unmatched_goals
            if not used & (1 << goal_ordinal[goal])
        )
        _require(len(unused) == 7,
                 "C state does not leave seven distinct goal domains")
        for goals in combinations(unused, 2):
            factor = buffer_pair_factor(problem.root_ordinal, goals)
            _require(factor.source_catalog_sha256 == catalog_sha256,
                     "Z factor is not bound to C's literal catalog")
            factor_queries += 1
            for composition, pair_count in factor.profile_augmentation:
                by_nu[nu_c + composition[PROFILE_ORDER.index("222")]] += (
                    core_count * pair_count
                )
                by_profile[composition] += core_count * pair_count
    return RootCZConservation(
        problem.root_ordinal,
        "literal_C_times_Z",
        problem.problem_sha256,
        len(states),
        core_population,
        factor_queries,
        tuple(by_nu),
        tuple(by_profile[row]
              for row in TWO_BUFFER_SPECIAL_PROFILE_COMPOSITIONS),
    )


@lru_cache(maxsize=None)
def _nu_contraction(
    signature: tuple[
        tuple[int, int, tuple[tuple[int, int], ...]], ...
    ],
) -> tuple[int, ...]:
    """Fresh exact role DP on one canonical low/222 projection signature."""

    states: dict[tuple[int, int, int], int] = {(0, 0, 0): 1}
    for zero_low, zero_222, port_counts in signature:
        output: dict[tuple[int, int, int], int] = defaultdict(int)
        for (zero_count, port_mask, nu222), population in states.items():
            output[(zero_count, port_mask, nu222)] += population
            if zero_count < 2:
                if zero_low:
                    output[(zero_count + 1, port_mask, nu222)] += (
                        population * zero_low
                    )
                if zero_222:
                    output[(zero_count + 1, port_mask, nu222 + 1)] += (
                        population * zero_222
                    )
            for port, (low, high) in enumerate(port_counts):
                bit = 1 << port
                if port_mask & bit:
                    continue
                if low:
                    output[(zero_count, port_mask | bit, nu222)] += (
                        population * low
                    )
                if high:
                    output[(zero_count, port_mask | bit, nu222 + 1)] += (
                        population * high
                    )
        states = dict(output)
    return tuple(states.get((2, 63, nu222), 0) for nu222 in range(9))


def _profile_signature(
    root: AnchoredRoot, spectrum: RootPortSpectrum,
) -> tuple[tuple[tuple[int, ...], tuple[int, ...]], ...]:
    """Project literal exact zero profiles while keeping C port incidence."""

    domains = widened_margin_domains()
    rows = []
    for projection in spectrum.projections:
        zero = Counter(
            choice.profile
            for choice in domains[projection.goal].nonlinear_choices
            if not choice.junk_mask & root.boundary_mask
        )
        zero_counts = tuple(zero[profile] for profile in SPECIAL_PROFILES)
        _require(
            (sum(zero_counts[:-1]), zero_counts[-1])
            == projection.zero_counts,
            "exact zero profiles do not collapse to the C projection",
        )
        rows.append((
            zero_counts,
            tuple(sum(pair) for pair in projection.port_counts),
        ))
    return tuple(rows)


@lru_cache(maxsize=None)
def _profile_contraction(
    signature: tuple[tuple[tuple[int, ...], tuple[int, ...]], ...],
) -> tuple[int, ...]:
    """Fresh exact role DP classified by the two Z profile labels."""

    initial = (0, 0, 0, 0)
    states: dict[tuple[int, int, tuple[int, ...]], int] = {
        (0, 0, initial): 1
    }
    for zero_profiles, port_counts in signature:
        output: dict[tuple[int, int, tuple[int, ...]], int] = defaultdict(int)
        for (zero_count, port_mask, composition), population in states.items():
            output[(zero_count, port_mask, composition)] += population
            if zero_count < 2:
                for profile, count in enumerate(zero_profiles):
                    if count:
                        changed = list(composition)
                        changed[profile] += 1
                        output[(zero_count + 1, port_mask, tuple(changed))] += (
                            population * count
                        )
            for port, count in enumerate(port_counts):
                bit = 1 << port
                if count and not port_mask & bit:
                    output[(zero_count, port_mask | bit, composition)] += (
                        population * count
                    )
        states = dict(output)
    return tuple(
        states.get((2, 63, composition), 0)
        for composition in TWO_BUFFER_SPECIAL_PROFILE_COMPOSITIONS
    )


@lru_cache(maxsize=EXPECTED_ORBIT_COUNT)
def projected_root_cz_conservation(root_ordinal: int) -> RootCZConservation:
    """Contract one root from literal projected count rows, independently."""

    problem = _canonical_problem(root_ordinal)
    root = anchored_roots()[root_ordinal]
    spectrum = root_port_spectrum(root)
    by_nu = _nu_contraction(spectrum.canonical_signature)
    by_profile = _profile_contraction(_profile_signature(root, spectrum))
    # These execution-shape counters describe the bounded recurrence, not C
    # concrete words; the literal control above owns that stronger meaning.
    return RootCZConservation(
        root_ordinal,
        "projected_signature",
        problem.problem_sha256,
        len(spectrum.canonical_signature),
        sum(spectrum.coefficient(6, nu) for nu in range(7)) // (25**7),
        78,
        by_nu,
        by_profile,
    )


def _transport_profile_row(
    row: tuple[int, ...], transport: RootTransport,
) -> tuple[int, ...]:
    target_ordinal = {
        composition: index
        for index, composition in enumerate(
            TWO_BUFFER_SPECIAL_PROFILE_COMPOSITIONS
        )
    }
    image = tuple(
        SPECIAL_PROFILES.index(transport.symmetry.profile_image(profile))
        for profile in SPECIAL_PROFILES
    )
    output = [0] * len(row)
    for composition, value in zip(
        TWO_BUFFER_SPECIAL_PROFILE_COMPOSITIONS, row
    ):
        changed = [0] * len(SPECIAL_PROFILES)
        for source, count in enumerate(composition):
            changed[image[source]] += count
        output[target_ordinal[tuple(changed)]] += value
    return tuple(output)


@lru_cache(maxsize=1)
def all_root_cz_conservation_report() -> dict[str, object]:
    """Prove the all-root C x Z augmentation and both frozen marginal tables."""

    transports = anchor_root_transports()
    orbit_sizes = Counter(
        transport.representative_ordinal for transport in transports
    )
    _require(len(transports) == 7_633
             and len(orbit_sizes) == EXPECTED_ORBIT_COUNT
             and sum(orbit_sizes.values()) == 7_633,
             "C/Z conservation transport cover changed")
    representative_rows = {
        ordinal: projected_root_cz_conservation(ordinal)
        for ordinal in sorted(orbit_sizes)
    }
    by_nu = _sum_vectors(tuple(
        tuple(value * orbit_sizes[ordinal]
              for value in representative_rows[ordinal].two_buffer_by_nu222)
        for ordinal in sorted(orbit_sizes)
    ), 9)
    by_profile = _sum_vectors(tuple(
        _transport_profile_row(
            representative_rows[transport.representative_ordinal]
            .two_buffer_by_zero_profile_multiset,
            transport,
        )
        for transport in transports
    ), 10)
    signatures = {
        root_port_spectrum(anchored_roots()[ordinal]).canonical_signature
        for ordinal in orbit_sizes
    }
    _require(len(signatures) == EXPECTED_PROJECTED_SIGNATURE_COUNT,
             "C/Z projected signature quotient changed")
    _require(by_nu == EXPECTED_H8_AGGREGATES["two_buffer_by_nu222"]
             and by_profile == EXPECTED_H8_TWO_BUFFER_BY_SPECIAL_PROFILE
             and sum(by_nu) == sum(by_profile) == EXPECTED_CZ_TOTAL,
             "new C x Z contraction differs from the frozen Plan-10 inventory")
    payload: dict[str, object] = {
        "kind": "plan11_C_times_Z_conservation_v1",
        "status": "passed",
        "root_count": len(transports),
        "representative_count": len(orbit_sizes),
        "projected_signature_count": len(signatures),
        "producer": (
            "fresh_role_DP_on_literal_projected_rows_plus_exact_"
            "fixed_anchor_profile_transport"
        ),
        "two_buffer_by_nu222": list(by_nu),
        "profiles": list(SPECIAL_PROFILES),
        "two_buffer_profile_compositions": [
            list(row) for row in TWO_BUFFER_SPECIAL_PROFILE_COMPOSITIONS
        ],
        "two_buffer_by_zero_profile_multiset": list(by_profile),
        "two_buffer_augmentation": sum(by_nu),
        "full_mask_support_claimed": False,
        "repeated_port_h8_started": False,
    }
    payload["conservation_sha256"] = stable_digest(payload)
    return payload


def literal_cz_controls_report(
    roots: tuple[int, ...] = DEFAULT_LITERAL_CONTROL_ROOTS,
) -> dict[str, object]:
    """Cross-check selected full literal C/Z factors against the fresh DP."""

    _require(type(roots) is tuple and roots
             and roots == tuple(sorted(set(roots))),
             "literal C/Z controls must be canonical distinct roots")
    rows = []
    for ordinal in roots:
        literal = literal_root_cz_conservation(ordinal)
        projected = projected_root_cz_conservation(ordinal)
        _require(literal.two_buffer_by_nu222
                 == projected.two_buffer_by_nu222
                 and literal.two_buffer_by_zero_profile_multiset
                 == projected.two_buffer_by_zero_profile_multiset,
                 "literal C/Z factors differ from the independent role DP")
        rows.append({
            **literal.to_data(),
            "projected_signature_agrees": True,
        })
    payload: dict[str, object] = {
        "kind": "plan11_literal_C_times_Z_controls_v1",
        "status": "passed",
        "rows": rows,
    }
    payload["controls_sha256"] = stable_digest(payload)
    return payload


__all__ = [
    "DEFAULT_LITERAL_CONTROL_ROOTS",
    "EXPECTED_CZ_TOTAL",
    "EXPECTED_PROJECTED_SIGNATURE_COUNT",
    "Plan11ConservationError",
    "RootCZConservation",
    "all_root_cz_conservation_report",
    "literal_cz_controls_report",
    "literal_root_cz_conservation",
    "projected_root_cz_conservation",
]
