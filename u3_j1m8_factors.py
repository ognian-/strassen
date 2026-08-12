"""Exact sparse factors for Plan 11's two-buffer ``J.1m8-2B`` lane.

The projected Plan-10 population is far too large to expand into pairs.  This
module instead keeps the two factors needed by the literal XOR convolution:

* ``BufferPairFactor`` binds two distinct unused goal domains and answers
  exact queries by pair XOR, ``nu_222``, and profile multiset.  It retains
  concrete multiplicity and a first replayable pair without materializing
  the Cartesian product.
* ``FiveFlexibleFactor`` binds five flexible goal domains and answers exact
  syndrome queries.  The mathematical factor is the complete ``25^5``
  product; query results and witnesses are cached, while bounded direct
  materialization remains available for independent controls.

Both factors are root- and source-bound.  Compression never asserts that
concrete columns with the same GF(2) mask have the same rational fiber.
"""

from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import dataclass
from functools import lru_cache
from itertools import product
from math import prod
from typing import Iterable, Iterator, Sequence

from u3_anchor import AnchoredRoot, anchored_roots
from u3_branch import stable_digest
from u3_j1m6 import (
    FlexibleDomain,
    FlexibleOption,
    J1M6Problem,
    problem_from_root,
    replay_flexible_witness,
    solve_flexible,
)
from u3_j1m7_buffers import (
    PROFILE_ORDER,
    RootBufferCatalog,
    SeedBoundaryZeroBuffer,
    root_buffer_catalog,
)


PAIR_FACTOR_SCHEMA_VERSION = 1
FLEXIBLE_FACTOR_SCHEMA_VERSION = 1
PLAN11_FLEXIBLE_AUGMENTATION = 25**5

# Filled from the literal root-0 first-goal-pair factor after its independent
# direct-query control.  This is deliberately a pair-only source digest; it
# is not Plan 10's joint C x Z augmentation digest.
EXPECTED_ROOT0_PAIR_FACTOR_SHA256 = (
    "c3f6200e1ed28de2033894fbf6b877d950124e6bd74476d965cb85f86b530ff2"
)


class J1M8FactorError(ValueError):
    """A pair/flexible factor, query, or replay is malformed."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise J1M8FactorError(message)


def _is_digest(value: object) -> bool:
    return (type(value) is str and len(value) == 64
            and all(character in "0123456789abcdef" for character in value))


def root_flexible_catalog_sha256(problem: J1M6Problem) -> str:
    """Bind all thirteen literal flexible domains of one root problem."""

    _require(type(problem) is J1M6Problem,
             "root flexible catalog needs a typed six-port problem")
    return stable_digest({
        "schema": "plan11_root_flexible_catalog_v1",
        "root_ordinal": problem.root_ordinal,
        "problem_sha256": problem.problem_sha256,
        "domains": [[
            domain.goal,
            [[option.column, hex(option.junk_mask)]
             for option in domain.options],
        ] for domain in problem.flexible_domains],
    })


def _mask_cells(mask: int) -> tuple[int, ...]:
    _require(type(mask) is int and mask >= 0, "mask is not a nonnegative integer")
    cells = []
    while mask:
        bit = mask & -mask
        cells.append(bit.bit_length() - 1)
        mask ^= bit
    return tuple(cells)


ProfileMultiset = tuple[int, int, int, int]


def profile_multiset(profiles: Iterable[str]) -> ProfileMultiset:
    """Return the canonical ``(122,212,221,222)`` multiplicity tuple."""

    typed = tuple(profiles)
    _require(all(profile in PROFILE_ORDER for profile in typed),
             "buffer pair contains an unknown profile")
    counts = Counter(typed)
    return tuple(counts[profile] for profile in PROFILE_ORDER)  # type: ignore[return-value]


def _validate_profile_multiset(value: ProfileMultiset) -> None:
    _require(type(value) is tuple and len(value) == len(PROFILE_ORDER)
             and all(type(count) is int and count >= 0 for count in value)
             and sum(value) == 2,
             "buffer profile multiset must contain exactly two profiles")


def _pair_witness_key(
    pair: tuple[SeedBoundaryZeroBuffer, SeedBoundaryZeroBuffer],
) -> tuple[int, int]:
    return pair[0].column, pair[1].column


@dataclass(frozen=True, slots=True)
class BufferPairKey:
    """One key of ``Z_R(V,q_B,nu_b,pi)``."""

    goals: tuple[int, int]
    xor_mask: int
    nu_222: int
    profiles: ProfileMultiset

    def __post_init__(self) -> None:
        _require(type(self.goals) is tuple and len(self.goals) == 2
                 and self.goals == tuple(sorted(set(self.goals))),
                 "buffer pair goals must be two sorted distinct goals")
        _require(type(self.xor_mask) is int and self.xor_mask >= 0,
                 "buffer pair XOR is malformed")
        _require(type(self.nu_222) is int and 0 <= self.nu_222 <= 2,
                 "buffer pair nu_222 is malformed")
        _validate_profile_multiset(self.profiles)
        _require(self.nu_222 == self.profiles[PROFILE_ORDER.index("222")],
                 "buffer pair nu_222 disagrees with its profile multiset")

    def to_data(self) -> list[object]:
        return [list(self.goals), hex(self.xor_mask), self.nu_222,
                list(self.profiles)]


@dataclass(frozen=True, slots=True)
class BufferPairBucket:
    """Exact multiplicity and first concrete preimage of one pair key."""

    key: BufferPairKey
    multiplicity: int
    first_pair: tuple[SeedBoundaryZeroBuffer, SeedBoundaryZeroBuffer]
    mutual_overlap: int

    def __post_init__(self) -> None:
        _require(type(self.key) is BufferPairKey
                 and type(self.multiplicity) is int and self.multiplicity > 0,
                 "buffer pair bucket count is malformed")
        _require(type(self.first_pair) is tuple and len(self.first_pair) == 2
                 and all(type(item) is SeedBoundaryZeroBuffer
                         for item in self.first_pair),
                 "buffer pair first witness is malformed")
        left, right = self.first_pair
        _require((left.goal, right.goal) == self.key.goals
                 and left.root_ordinal == right.root_ordinal
                 and left.column != right.column,
                 "buffer pair witness has foreign, repeated, or reordered terms")
        _require(left.junk_mask ^ right.junk_mask == self.key.xor_mask,
                 "buffer pair witness has the wrong XOR")
        profiles = profile_multiset((left.profile, right.profile))
        _require(profiles == self.key.profiles
                 and sum(item.is_222 for item in self.first_pair)
                 == self.key.nu_222,
                 "buffer pair witness has the wrong profiles")
        overlap = (left.junk_mask & right.junk_mask).bit_count()
        _require(type(self.mutual_overlap) is int
                 and self.mutual_overlap == overlap
                 and self.key.xor_mask.bit_count()
                 == left.mask_size + right.mask_size - 2 * overlap,
                 "buffer pair overlap annotation is malformed")

    def to_data(self) -> list[object]:
        return [self.key.to_data(), self.multiplicity,
                [item.column for item in self.first_pair], self.mutual_overlap]


def _buffer_rows(buffers: Sequence[SeedBoundaryZeroBuffer]) -> list[object]:
    return [[item.goal, item.to_data()] for item in buffers]


def _pair_factor_digest(
    root_ordinal: int,
    goals: tuple[int, int],
    source_catalog_sha256: str,
    left: tuple[SeedBoundaryZeroBuffer, ...],
    right: tuple[SeedBoundaryZeroBuffer, ...],
) -> str:
    return stable_digest({
        "schema": "plan11_buffer_pair_factor_v1",
        "schema_version": PAIR_FACTOR_SCHEMA_VERSION,
        "semantics": "unordered_distinct_goal_pair_xor",
        "root_ordinal": root_ordinal,
        "goals": list(goals),
        "source_catalog_sha256": source_catalog_sha256,
        "left": _buffer_rows(left),
        "right": _buffer_rows(right),
    })


def _canonical_buffers(
    buffers: Sequence[SeedBoundaryZeroBuffer],
    *,
    root_ordinal: int,
    goal: int,
) -> tuple[SeedBoundaryZeroBuffer, ...]:
    typed = tuple(buffers)
    _require(typed and all(type(item) is SeedBoundaryZeroBuffer for item in typed),
             "buffer factor domain is empty or untyped")
    _require(all((item.root_ordinal, item.goal) == (root_ordinal, goal)
                 for item in typed),
             "buffer factor domain contains a foreign root or goal")
    _require(tuple(item.column for item in typed)
             == tuple(sorted({item.column for item in typed})),
             "buffer factor domain is reordered or repeats a concrete column")
    return typed


@lru_cache(maxsize=128)
def _buffers_by_mask(
    buffers: tuple[SeedBoundaryZeroBuffer, ...],
) -> dict[int, tuple[SeedBoundaryZeroBuffer, ...]]:
    grouped: dict[int, list[SeedBoundaryZeroBuffer]] = defaultdict(list)
    for item in buffers:
        grouped[item.junk_mask].append(item)
    return {mask: tuple(rows) for mask, rows in grouped.items()}


@dataclass(frozen=True, slots=True)
class BufferPairFactor:
    """Lossless demanded-XOR view of one root-local unordered goal pair."""

    root_ordinal: int
    goals: tuple[int, int]
    source_catalog_sha256: str
    left_buffers: tuple[SeedBoundaryZeroBuffer, ...]
    right_buffers: tuple[SeedBoundaryZeroBuffer, ...]
    pair_only_sha256: str

    def __post_init__(self) -> None:
        _require(type(self.root_ordinal) is int and self.root_ordinal >= 0,
                 "pair factor root ordinal is malformed")
        _require(type(self.goals) is tuple and len(self.goals) == 2
                 and self.goals == tuple(sorted(set(self.goals))),
                 "pair factor goals are not a canonical two-set")
        _require(_is_digest(self.source_catalog_sha256),
                 "pair factor source digest is malformed")
        _canonical_buffers(self.left_buffers, root_ordinal=self.root_ordinal,
                           goal=self.goals[0])
        _canonical_buffers(self.right_buffers, root_ordinal=self.root_ordinal,
                           goal=self.goals[1])
        expected = _pair_factor_digest(
            self.root_ordinal, self.goals, self.source_catalog_sha256,
            self.left_buffers, self.right_buffers,
        )
        _require(self.pair_only_sha256 == expected,
                 "pair-only factor digest disagrees with its literal domains")

    @property
    def pair_count(self) -> int:
        """Return the exact augmentation of this pair factor."""

        return len(self.left_buffers) * len(self.right_buffers)

    @property
    def profile_augmentation(self) -> tuple[tuple[ProfileMultiset, int], ...]:
        """Return the exact profile-multiset augmentation without pair expansion."""

        left = Counter(item.profile for item in self.left_buffers)
        right = Counter(item.profile for item in self.right_buffers)
        output: Counter[ProfileMultiset] = Counter()
        for first in PROFILE_ORDER:
            for second in PROFILE_ORDER:
                output[profile_multiset((first, second))] += (
                    left[first] * right[second]
                )
        return tuple(sorted(output.items()))

    def query(
        self,
        xor_mask: int,
        *,
        nu_222: int | None = None,
        profiles: ProfileMultiset | None = None,
    ) -> tuple[BufferPairBucket, ...]:
        """Return all exact buckets with the demanded pair XOR.

        The lookup scans one literal domain and probes a mask index on the
        other.  Its cost is proportional to a goal-domain width plus the
        returned concrete preimages, never to the projected all-pair family.
        """

        _require(type(xor_mask) is int and xor_mask >= 0,
                 "demanded pair XOR is malformed")
        _require(nu_222 is None
                 or (type(nu_222) is int and 0 <= nu_222 <= 2),
                 "demanded pair nu_222 is malformed")
        if profiles is not None:
            _validate_profile_multiset(profiles)
            _require(nu_222 is None
                     or nu_222 == profiles[PROFILE_ORDER.index("222")],
                     "pair query filters disagree")

        grouped: dict[
            tuple[int, ProfileMultiset],
            tuple[int, tuple[SeedBoundaryZeroBuffer,
                             SeedBoundaryZeroBuffer]],
        ] = {}
        right_by_mask = _buffers_by_mask(self.right_buffers)
        for left in self.left_buffers:
            for right in right_by_mask.get(left.junk_mask ^ xor_mask, ()):
                pair_profiles = profile_multiset((left.profile, right.profile))
                pair_nu = pair_profiles[PROFILE_ORDER.index("222")]
                if ((nu_222 is not None and pair_nu != nu_222)
                        or (profiles is not None and pair_profiles != profiles)):
                    continue
                key = (pair_nu, pair_profiles)
                pair = (left, right)
                if key in grouped:
                    count, first = grouped[key]
                    grouped[key] = (count + 1,
                                    min(first, pair, key=_pair_witness_key))
                else:
                    grouped[key] = (1, pair)

        output = []
        for (pair_nu, pair_profiles), (count, first) in sorted(grouped.items()):
            key = BufferPairKey(self.goals, xor_mask, pair_nu, pair_profiles)
            output.append(BufferPairBucket(
                key, count, first,
                (first[0].junk_mask & first[1].junk_mask).bit_count(),
            ))
        return tuple(output)

    def iter_concrete_pairs(
        self,
        key: BufferPairKey,
        *,
        max_pairs: int | None = None,
    ) -> Iterator[tuple[SeedBoundaryZeroBuffer, SeedBoundaryZeroBuffer]]:
        """Reconstruct every concrete preimage of one compressed key."""

        _require(type(key) is BufferPairKey and key.goals == self.goals,
                 "concrete pair cursor received a foreign key")
        buckets = self.query(key.xor_mask, nu_222=key.nu_222,
                             profiles=key.profiles)
        expected = sum(bucket.multiplicity for bucket in buckets)
        _require(max_pairs is None
                 or (type(max_pairs) is int and max_pairs >= expected),
                 "concrete pair cursor exceeds its declared bound")
        emitted = 0
        right_by_mask = _buffers_by_mask(self.right_buffers)
        for left in self.left_buffers:
            for right in right_by_mask.get(left.junk_mask ^ key.xor_mask, ()):
                if (profile_multiset((left.profile, right.profile))
                        != key.profiles):
                    continue
                emitted += 1
                yield left, right
        _require(emitted == expected,
                 "concrete pair cursor lost a compressed preimage")


def buffer_pair_factor_from_domains(
    left: Sequence[SeedBoundaryZeroBuffer],
    right: Sequence[SeedBoundaryZeroBuffer],
    *,
    source_catalog_sha256: str | None = None,
) -> BufferPairFactor:
    """Build a strict pair factor from two literal domains (also for tests)."""

    first = tuple(left)
    second = tuple(right)
    _require(first and second, "pair factor needs two nonempty domains")
    root = first[0].root_ordinal
    goals = (first[0].goal, second[0].goal)
    if goals[0] > goals[1]:
        first, second = second, first
        goals = goals[1], goals[0]
    _require(goals[0] != goals[1],
             "buffer pair factor requires distinct goal domains")
    typed_left = _canonical_buffers(first, root_ordinal=root, goal=goals[0])
    typed_right = _canonical_buffers(second, root_ordinal=root, goal=goals[1])
    source = source_catalog_sha256 or stable_digest({
        "schema": "plan11_synthetic_pair_source_v1",
        "root_ordinal": root,
        "goals": list(goals),
        "left": _buffer_rows(typed_left),
        "right": _buffer_rows(typed_right),
    })
    _require(_is_digest(source), "pair source digest is malformed")
    digest = _pair_factor_digest(root, goals, source, typed_left, typed_right)
    return BufferPairFactor(root, goals, source, typed_left, typed_right, digest)


@lru_cache(maxsize=256)
def _root_pair_factor(root_ordinal: int, goals: tuple[int, int]) -> BufferPairFactor:
    catalog = root_buffer_catalog(root_ordinal)
    _require(goals == tuple(sorted(set(goals))) and len(goals) == 2
             and set(goals) <= set(catalog.unmatched_goals),
             "pair goals are not two unmatched goals of the root")
    by_goal = {domain.goal: domain.buffers for domain in catalog.domains}
    factor = buffer_pair_factor_from_domains(
        by_goal[goals[0]], by_goal[goals[1]],
        source_catalog_sha256=catalog.literal_catalog_sha256,
    )
    if (root_ordinal == 0
            and goals == tuple(catalog.unmatched_goals[:2])
            and EXPECTED_ROOT0_PAIR_FACTOR_SHA256):
        _require(factor.pair_only_sha256
                 == EXPECTED_ROOT0_PAIR_FACTOR_SHA256,
                 "root-0 pair-only factor digest changed")
    return factor


def buffer_pair_factor(
    root_or_catalog: int | AnchoredRoot | RootBufferCatalog,
    goals: Sequence[int],
) -> BufferPairFactor:
    """Return the cached exact pair factor for a canonical root and goal set."""

    pair = tuple(goals)
    _require(len(pair) == 2 and pair == tuple(sorted(set(pair))),
             "buffer pair goals must be a canonical two-set")
    if type(root_or_catalog) is RootBufferCatalog:
        catalog = root_or_catalog
        _require(set(pair) <= set(catalog.unmatched_goals),
                 "pair goals are foreign to the supplied catalog")
        by_goal = {domain.goal: domain.buffers for domain in catalog.domains}
        return buffer_pair_factor_from_domains(
            by_goal[pair[0]], by_goal[pair[1]],
            source_catalog_sha256=catalog.literal_catalog_sha256,
        )
    if type(root_or_catalog) is AnchoredRoot:
        root = root_or_catalog
        _require(anchored_roots()[root.ordinal] == root,
                 "pair factor root is not canonical")
        ordinal = root.ordinal
    else:
        _require(type(root_or_catalog) is int,
                 "pair factor needs a root ordinal, root, or catalog")
        ordinal = root_or_catalog
    _require(0 <= ordinal < len(anchored_roots()),
             "pair factor root ordinal is out of range")
    return _root_pair_factor(ordinal, pair)  # type: ignore[arg-type]


def direct_buffer_pair_query(
    factor: BufferPairFactor,
    xor_mask: int,
    *,
    nu_222: int | None = None,
    profiles: ProfileMultiset | None = None,
    max_pair_checks: int,
) -> tuple[BufferPairBucket, ...]:
    """Independently scan a bounded Cartesian product for one XOR query."""

    _require(type(factor) is BufferPairFactor,
             "direct pair query needs a pair factor")
    _require(type(max_pair_checks) is int
             and max_pair_checks >= factor.pair_count,
             "direct pair query exceeds its declared bound")
    _require(type(xor_mask) is int and xor_mask >= 0,
             "direct pair query XOR is malformed")
    if profiles is not None:
        _validate_profile_multiset(profiles)
    grouped: dict[
        tuple[int, ProfileMultiset],
        tuple[int, tuple[SeedBoundaryZeroBuffer, SeedBoundaryZeroBuffer]],
    ] = {}
    for left, right in product(factor.left_buffers, factor.right_buffers):
        if left.junk_mask ^ right.junk_mask != xor_mask:
            continue
        pair_profiles = profile_multiset((left.profile, right.profile))
        pair_nu = pair_profiles[PROFILE_ORDER.index("222")]
        if ((nu_222 is not None and pair_nu != nu_222)
                or (profiles is not None and pair_profiles != profiles)):
            continue
        key = (pair_nu, pair_profiles)
        pair = (left, right)
        if key in grouped:
            count, first = grouped[key]
            grouped[key] = (count + 1, min(first, pair, key=_pair_witness_key))
        else:
            grouped[key] = (1, pair)
    return tuple(BufferPairBucket(
        BufferPairKey(factor.goals, xor_mask, pair_nu, pair_profiles),
        count, first, (first[0].junk_mask & first[1].junk_mask).bit_count(),
    ) for (pair_nu, pair_profiles), (count, first)
                 in sorted(grouped.items()))


def direct_buffer_pair_buckets(
    factor: BufferPairFactor,
    *,
    max_pair_checks: int,
) -> tuple[BufferPairBucket, ...]:
    """Materialize every bucket for a bounded synthetic/small pair factor."""

    _require(type(max_pair_checks) is int
             and max_pair_checks >= factor.pair_count,
             "direct pair materialization exceeds its declared bound")
    grouped: dict[BufferPairKey, tuple[
        int, tuple[SeedBoundaryZeroBuffer, SeedBoundaryZeroBuffer]
    ]] = {}
    for left, right in product(factor.left_buffers, factor.right_buffers):
        xor_mask = left.junk_mask ^ right.junk_mask
        profiles = profile_multiset((left.profile, right.profile))
        key = BufferPairKey(
            factor.goals, xor_mask, profiles[PROFILE_ORDER.index("222")],
            profiles,
        )
        pair = (left, right)
        if key in grouped:
            count, first = grouped[key]
            grouped[key] = (count + 1, min(first, pair, key=_pair_witness_key))
        else:
            grouped[key] = (1, pair)
    return tuple(BufferPairBucket(
        key, count, first,
        (first[0].junk_mask & first[1].junk_mask).bit_count(),
    ) for key, (count, first) in sorted(
        grouped.items(), key=lambda row: (
            row[0].xor_mask, row[0].nu_222, row[0].profiles,
        )))


@dataclass(frozen=True, slots=True)
class FlexibleSyndromeBucket:
    """One exact coefficient ``F_R(W,s)`` and first concrete witness."""

    syndrome: int
    solution_count: int
    first_witness: tuple[int, ...]

    def __post_init__(self) -> None:
        _require(type(self.syndrome) is int and self.syndrome >= 0
                 and type(self.solution_count) is int
                 and self.solution_count > 0,
                 "flexible syndrome bucket is malformed")
        _require(type(self.first_witness) is tuple
                 and len(self.first_witness) == 5
                 and all(type(column) is int and column >= 0
                         for column in self.first_witness),
                 "flexible syndrome first witness is malformed")

    def to_data(self) -> list[object]:
        return [hex(self.syndrome), self.solution_count,
                list(self.first_witness)]


def _flexible_factor_digest(
    root_ordinal: int,
    problem_sha256: str,
    domains: tuple[FlexibleDomain, ...],
) -> str:
    return stable_digest({
        "schema": "plan11_five_flexible_factor_v1",
        "schema_version": FLEXIBLE_FACTOR_SCHEMA_VERSION,
        "root_ordinal": root_ordinal,
        "problem_sha256": problem_sha256,
        "domains": [[domain.goal, [[option.column, hex(option.junk_mask)]
                                    for option in domain.options]]
                    for domain in domains],
    })


@lru_cache(maxsize=16_384)
def _cached_flexible_query(
    domains: tuple[FlexibleDomain, ...], syndrome: int,
) -> FlexibleSyndromeBucket | None:
    result = solve_flexible(domains, syndrome)
    if result.solution_count == 0:
        return None
    witness = tuple(result.first_witness or ())
    replay_flexible_witness(domains, syndrome, witness)
    return FlexibleSyndromeBucket(syndrome, result.solution_count, witness)


@dataclass(frozen=True, slots=True)
class FiveFlexibleFactor:
    """Complete exact flexible factor, represented by cached syndrome queries."""

    root_ordinal: int
    problem_sha256: str
    goals: tuple[int, ...]
    domains: tuple[FlexibleDomain, ...]
    factor_sha256: str

    def __post_init__(self) -> None:
        _require(type(self.root_ordinal) is int and self.root_ordinal >= 0
                 and _is_digest(self.problem_sha256),
                 "five-flexible factor provenance is malformed")
        _require(type(self.goals) is tuple and len(self.goals) == 5
                 and self.goals == tuple(sorted(set(self.goals))),
                 "five-flexible goals must be a canonical five-set")
        _require(type(self.domains) is tuple and len(self.domains) == 5
                 and tuple(domain.goal for domain in self.domains) == self.goals,
                 "five-flexible domains do not match their goal set")
        expected = _flexible_factor_digest(
            self.root_ordinal, self.problem_sha256, self.domains,
        )
        _require(self.factor_sha256 == expected,
                 "five-flexible factor digest disagrees with its domains")

    @property
    def augmentation(self) -> int:
        """Return the complete product count, without syndrome expansion."""

        return prod(len(domain.options) for domain in self.domains)

    @property
    def is_plan11_full_factor(self) -> bool:
        return all(len(domain.options) == 25 for domain in self.domains)

    @property
    def plan11_augmentation(self) -> int:
        _require(self.is_plan11_full_factor
                 and self.augmentation == PLAN11_FLEXIBLE_AUGMENTATION,
                 "flexible factor is not the canonical 25^5 Plan-11 factor")
        return self.augmentation

    def query(self, syndrome: int) -> FlexibleSyndromeBucket | None:
        """Return the exact coefficient at any syndrome of weight 0 through 5."""

        _require(type(syndrome) is int and syndrome >= 0,
                 "flexible syndrome demand is malformed")
        if syndrome.bit_count() > 5:
            return None
        return _cached_flexible_query(self.domains, syndrome)

    @property
    def even_demands(self) -> "EvenFlexibleDemandView":
        """Return the separate 0/2/4 demand view used by J.1m8-2B."""

        return EvenFlexibleDemandView(self)


@dataclass(frozen=True, slots=True)
class EvenFlexibleDemandView:
    """Parity-filtered query surface; it is not the full flexible factor."""

    factor: FiveFlexibleFactor

    def __post_init__(self) -> None:
        _require(type(self.factor) is FiveFlexibleFactor,
                 "even demand view contains a foreign factor")

    @property
    def allowed_weights(self) -> tuple[int, int, int]:
        return 0, 2, 4

    def query(self, syndrome: int) -> FlexibleSyndromeBucket | None:
        _require(type(syndrome) is int and syndrome >= 0
                 and syndrome.bit_count() in self.allowed_weights,
                 "two-buffer flexible demand must have weight 0, 2, or 4")
        return self.factor.query(syndrome)


def five_flexible_factor_from_domains(
    domains: Sequence[FlexibleDomain],
    *,
    root_ordinal: int = 0,
    problem_sha256: str | None = None,
) -> FiveFlexibleFactor:
    """Build a complete exact factor from five domains (also for controls)."""

    typed = tuple(domains)
    _require(len(typed) == 5
             and all(type(domain) is FlexibleDomain for domain in typed),
             "flexible factor needs five typed domains")
    typed = tuple(sorted(typed, key=lambda domain: domain.goal))
    goals = tuple(domain.goal for domain in typed)
    _require(len(set(goals)) == 5,
             "flexible factor domains repeat a goal")
    source = problem_sha256 or stable_digest({
        "schema": "plan11_synthetic_flexible_source_v1",
        "root_ordinal": root_ordinal,
        "domains": [[domain.goal, [[option.column, hex(option.junk_mask)]
                                    for option in domain.options]]
                    for domain in typed],
    })
    _require(type(root_ordinal) is int and root_ordinal >= 0
             and _is_digest(source),
             "flexible factor source provenance is malformed")
    digest = _flexible_factor_digest(root_ordinal, source, typed)
    return FiveFlexibleFactor(root_ordinal, source, goals, typed, digest)


@lru_cache(maxsize=256)
def _root_flexible_factor(
    root_ordinal: int, goals: tuple[int, ...],
) -> FiveFlexibleFactor:
    problem = problem_from_root(anchored_roots()[root_ordinal])
    _require(goals == tuple(sorted(set(goals))) and len(goals) == 5
             and set(goals) <= set(problem.unmatched_goals),
             "flexible goals are not five unmatched goals of the root")
    by_goal = {domain.goal: domain for domain in problem.flexible_domains}
    factor = five_flexible_factor_from_domains(
        tuple(by_goal[goal] for goal in goals),
        root_ordinal=root_ordinal,
        problem_sha256=problem.problem_sha256,
    )
    _require(factor.plan11_augmentation == PLAN11_FLEXIBLE_AUGMENTATION,
             "root flexible factor lost its 25^5 augmentation")
    return factor


def five_flexible_factor(
    root_or_problem: int | AnchoredRoot | J1M6Problem,
    goals: Sequence[int],
) -> FiveFlexibleFactor:
    """Return the cached canonical five-flexible factor for one root."""

    key = tuple(goals)
    _require(len(key) == 5 and key == tuple(sorted(set(key))),
             "flexible goals must be a canonical five-set")
    if type(root_or_problem) is J1M6Problem:
        problem = root_or_problem
        canonical = problem_from_root(anchored_roots()[problem.root_ordinal])
        _require(problem == canonical,
                 "flexible factor problem is not the canonical root problem")
        ordinal = problem.root_ordinal
    elif type(root_or_problem) is AnchoredRoot:
        root = root_or_problem
        _require(anchored_roots()[root.ordinal] == root,
                 "flexible factor root is not canonical")
        ordinal = root.ordinal
    else:
        _require(type(root_or_problem) is int,
                 "flexible factor needs a root ordinal, root, or problem")
        ordinal = root_or_problem
    _require(0 <= ordinal < len(anchored_roots()),
             "flexible factor root ordinal is out of range")
    return _root_flexible_factor(ordinal, key)


def direct_flexible_query(
    factor: FiveFlexibleFactor,
    syndrome: int,
    *,
    max_transitions: int,
) -> FlexibleSyndromeBucket | None:
    """Independently count one syndrome by bounded depth-first enumeration."""

    _require(type(factor) is FiveFlexibleFactor
             and type(syndrome) is int and syndrome >= 0,
             "direct flexible query is malformed")
    _require(type(max_transitions) is int and max_transitions >= 0,
             "direct flexible transition bound is malformed")
    suffix_union = [0] * 6
    for layer in range(4, -1, -1):
        union = 0
        for option in factor.domains[layer].options:
            union |= option.junk_mask
        suffix_union[layer] = suffix_union[layer + 1] | union

    count = 0
    first: tuple[int, ...] | None = None
    transitions = 0

    def visit(layer: int, parity: int, witness: tuple[int, ...]) -> None:
        nonlocal count, first, transitions
        if layer == 5:
            if parity == syndrome:
                count += 1
                first = witness if first is None else min(first, witness)
            return
        for option in factor.domains[layer].options:
            transitions += 1
            _require(transitions <= max_transitions,
                     "direct flexible query exceeded its transition bound")
            new_parity = parity ^ option.junk_mask
            if (syndrome ^ new_parity) & ~suffix_union[layer + 1]:
                continue
            visit(layer + 1, new_parity, witness + (option.column,))

    if syndrome.bit_count() <= 5:
        visit(0, 0, ())
    if count == 0:
        return None
    typed = FlexibleSyndromeBucket(syndrome, count, first or ())
    replay_flexible_witness(factor.domains, syndrome, typed.first_witness)
    return typed


def direct_flexible_buckets(
    factor: FiveFlexibleFactor,
    *,
    max_choices: int,
) -> tuple[FlexibleSyndromeBucket, ...]:
    """Materialize the whole factor only when its Cartesian product is bounded."""

    _require(type(factor) is FiveFlexibleFactor
             and type(max_choices) is int
             and max_choices >= factor.augmentation,
             "direct flexible materialization exceeds its declared bound")
    counts: Counter[int] = Counter()
    first: dict[int, tuple[int, ...]] = {}
    for choices in product(*(domain.options for domain in factor.domains)):
        syndrome = 0
        witness = []
        for option in choices:
            syndrome ^= option.junk_mask
            witness.append(option.column)
        typed_witness = tuple(witness)
        counts[syndrome] += 1
        first[syndrome] = min(first.get(syndrome, typed_witness), typed_witness)
    _require(sum(counts.values()) == factor.augmentation,
             "direct flexible materialization lost choices")
    output = tuple(FlexibleSyndromeBucket(
        syndrome, counts[syndrome], first[syndrome]
    ) for syndrome in sorted(counts))
    for bucket in output:
        replay_flexible_witness(
            factor.domains, bucket.syndrome, bucket.first_witness,
        )
    return output


@dataclass(frozen=True, slots=True)
class PairFlexibleDemand:
    """One queried summand of the Plan-11 XOR convolution."""

    rho_mask: int
    pair_xor: int
    flexible_syndrome: int
    pair_buckets: tuple[BufferPairBucket, ...]
    flexible_bucket: FlexibleSyndromeBucket | None

    def __post_init__(self) -> None:
        _require(type(self.rho_mask) is int and self.rho_mask >= 0
                 and type(self.pair_xor) is int and self.pair_xor >= 0
                 and self.flexible_syndrome
                 == self.rho_mask ^ self.pair_xor,
                 "convolution demand masks do not close")
        _require(type(self.pair_buckets) is tuple
                 and all(bucket.key.xor_mask == self.pair_xor
                         for bucket in self.pair_buckets),
                 "convolution demand contains a foreign pair bucket")
        _require(self.flexible_bucket is None
                 or self.flexible_bucket.syndrome == self.flexible_syndrome,
                 "convolution demand contains a foreign flexible bucket")

    @property
    def decorated_multiplicity(self) -> int:
        if self.flexible_bucket is None:
            return 0
        return (sum(bucket.multiplicity for bucket in self.pair_buckets)
                * self.flexible_bucket.solution_count)


def query_pair_flexible_demand(
    pair_factor: BufferPairFactor,
    flexible_factor: FiveFlexibleFactor,
    rho_mask: int,
    pair_xor: int,
    *,
    nu_222: int | None = None,
    profiles: ProfileMultiset | None = None,
) -> PairFlexibleDemand:
    """Query one ``q_B`` orientation of ``rho XOR q_B XOR s = 0``."""

    _require(type(pair_factor) is BufferPairFactor
             and type(flexible_factor) is FiveFlexibleFactor,
             "convolution demand needs typed factors")
    _require(pair_factor.root_ordinal == flexible_factor.root_ordinal
             and not (set(pair_factor.goals) & set(flexible_factor.goals)),
             "convolution factors have foreign roots or overlapping goal roles")
    _require(type(rho_mask) is int and rho_mask >= 0
             and type(pair_xor) is int and pair_xor >= 0,
             "convolution masks are malformed")
    syndrome = rho_mask ^ pair_xor
    pairs = pair_factor.query(
        pair_xor, nu_222=nu_222, profiles=profiles,
    )
    flexible = (flexible_factor.even_demands.query(syndrome)
                if syndrome.bit_count() in (0, 2, 4) else None)
    return PairFlexibleDemand(rho_mask, pair_xor, syndrome, pairs, flexible)


__all__ = [
    "BufferPairBucket",
    "BufferPairFactor",
    "BufferPairKey",
    "EXPECTED_ROOT0_PAIR_FACTOR_SHA256",
    "EvenFlexibleDemandView",
    "FLEXIBLE_FACTOR_SCHEMA_VERSION",
    "FiveFlexibleFactor",
    "FlexibleSyndromeBucket",
    "J1M8FactorError",
    "PAIR_FACTOR_SCHEMA_VERSION",
    "PLAN11_FLEXIBLE_AUGMENTATION",
    "PairFlexibleDemand",
    "ProfileMultiset",
    "buffer_pair_factor",
    "buffer_pair_factor_from_domains",
    "direct_buffer_pair_buckets",
    "direct_buffer_pair_query",
    "direct_flexible_buckets",
    "direct_flexible_query",
    "five_flexible_factor",
    "five_flexible_factor_from_domains",
    "profile_multiset",
    "query_pair_flexible_demand",
    "root_flexible_catalog_sha256",
]
