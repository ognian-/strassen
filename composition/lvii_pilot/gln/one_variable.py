"""Two-colour twist measurements on a finite cyclic set of nonzero roots.

The calculation uses exponents, retaining integral multiplicities. There is
no rounding of the measured roots and no need to evaluate the characters.
"""

from collections import Counter, defaultdict
from itertools import combinations, combinations_with_replacement, pairwise, product
from math import gcd


def add(a, b):
    return tuple(i + j for i, j in zip(a, b, strict=True))


def shifted(a, k):
    k %= len(a)
    return a[-k:] + a[:-k]


def read(a, b, probes):
    return tuple(add(shifted(a, h), b) for h in probes)


def boxes(a, b, probes):
    """Offsets on the selected list, one interval per relative orbit."""
    assert probes and len(a) == len(b) > 0
    q = len(a)
    d = gcd(q, *(i - probes[0] for i in probes))
    c = shifted(b, -probes[0])
    return [(-min(a[l::d]), min(c[l::d])) for l in range(d)]


def ranks(a, b, probes):
    """Count all compatible inputs split by marked size."""
    limits = boxes(a, b, probes)
    size = len(a) // len(limits)
    counts = Counter({sum(a): 1})
    for left, right in limits:
        next_counts = Counter()
        for old, count in counts.items():
            for i in range(left, right + 1):
                next_counts[old + size * i] += count
        counts = next_counts
    return counts


def distance(q, probes, bound):
    """Worst-case Hamming distance for unknown or known size."""
    assert q > 0 and probes and bound >= 0
    return len(probes) - max(
        (
            max(Counter(z % (q // m) for z in probes).values())
            for m in range(1, min(bound, q) + 1)
            if q % m == 0
        ),
        default=0,
    )


def best(q, count, bound):
    m = max((i for i in range(1, min(bound, q) + 1) if q % i == 0), default=0)
    return count - (m * count + q - 1) // q


def compositions(n, parts):
    for cuts in combinations(range(n + parts - 1), parts - 1):
        p = (-1, *cuts, n + parts - 1)
        yield tuple(b - a - 1 for a, b in pairwise(p))


def saturation():
    """Enumerate all histories and compare fibres to the interval formula."""
    total = 0
    nontrivial = 0
    outcomes = 0
    degree = 0
    for q, n in [(2, 5), (3, 5), (4, 4), (5, 3), (6, 3)]:
        for i in range(1, q + 1):
            for probes in combinations(range(q), i):
                for weight in range(1, n + 1):
                    grouped = defaultdict(list)
                    for w in compositions(weight, q * 2):
                        a, b = w[:q], w[q:]
                        grouped[read(a, b, probes)].append((a, b))
                    for items in grouped.values():
                        count = Counter(sum(a) for a, b in items)
                        outcomes += 1
                        nontrivial += len(items) > 1
                        degree = max(degree, len(items))
                        for a, b in items:
                            assert ranks(a, b, probes) == count
                            total += 1
    return {
        "histories": total,
        "fibres": outcomes,
        "multiple": nontrivial,
        "max_size": degree,
    }


def minimum(q, marked, rest, probes, known):
    """Independent code distance test by detecting collisions after deletions."""
    n = marked + rest
    rows = [(w[:q], w[q:]) for w in compositions(n, 2 * q)]
    possible = defaultdict(list)
    for a, b in rows:
        possible[sum(a)].append(read(a, b, probes))
    left = possible[marked]
    right = left if known else [x for y in possible.values() for x in y]
    for errors in range(len(probes)):
        for chosen in combinations(range(len(probes)), len(probes) - errors):
            signatures = Counter(tuple(r[j] for j in chosen) for r in right)
            if any(signatures[tuple(r[j] for j in chosen)] > 1 for r in left):
                return errors
    return len(probes)


def distances():
    trials = designed = 0
    for q in range(2, 7):
        for probes in ((1, 1, 2), tuple(range(q)), (0, 2, 4, 0), (0, 3, 1)):
            for marked, rest in ((0, 1), (1, 1), (1, 2), (2, 0)):
                for known in (False, True):
                    bound = (min if known else max)(marked, rest)
                    assert minimum(q, marked, rest, probes, known) == distance(
                        q, probes, bound
                    )
                    trials += 1
    for q in range(2, 10):
        for l, b in product(range(1, 6), range(q + 1)):
            optimal = best(q, l, b)
            assert optimal == distance(q, tuple(range(l)), b)
            assert optimal == max(
                distance(q, probe, b)
                for probe in combinations_with_replacement(range(q), l)
            )
            designed += 1
    return {"all_inputs": trials, "all_designs": designed}


def run():
    # A subgroup of order three with two relevant cosets.
    a, b = (2, 0, 2, 0, 3, 1), (0, 1, 1, 2, 1, 1)
    first, second = (0, 2, 4), (0, 1, 2)
    return {
        "counting": saturation(),
        "hamming": distances(),
        "example": [
            {
                "marked": a,
                "other": b,
                "phases": pr,
                "intervals": boxes(a, b, pr),
                "sizes": sorted(ranks(a, b, pr).items()),
            }
            for pr in (first, second)
        ],
        "calendar": [
            [q, l, a, b, best(q, l, min(a, b)), best(q, l, max(a, b))]
            for q, l, a, b in (
                (6, 4, 1, 4),
                (6, 6, 2, 3),
                (12, 8, 2, 5),
                (15, 8, 2, 5),
                (30, 14, 4, 11),
            )
        ],
    }
