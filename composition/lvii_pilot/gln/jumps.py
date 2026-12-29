"""Two return-angle derivative readings at r=11, keeping positions and erasures."""

from collections import Counter
from functools import lru_cache
from itertools import combinations, pairwise
from math import gcd

N = 24
VERT = range(N)
FULL = tuple(range(2 * N))
EDGES = tuple((j, (j + d) % N) for d in (4, 9) for j in VERT)
INDEX = {tuple(sorted(e)): i for i, e in enumerate(EDGES)}
NEAR = tuple(
    tuple((i, v if t == u else u) for i, (u, v) in enumerate(EDGES) if t in (u, v))
    for t in VERT
)


def wrapped(c):
    return [*c, c[0]]


def steps(paths):
    return sorted({INDEX[tuple(sorted(e))] for path in paths for e in pairwise(path)})


def omit(t):
    return [i for i in FULL if i not in t]


def designs():
    c = [0, 4, 8, 12, 21, 6, 15]
    h = [1, 10, 14, 18, 22, 7, 16]
    j = [2, 11, 20, 5, 9, 13, 17]
    s24 = steps([wrapped(c), wrapped(h), wrapped(j), [3, 7], [19, 15], [23, 8]])
    s25 = steps(
        [
            wrapped(c),
            wrapped([1, 10, 19, 23, 3, 7, 16]),
            wrapped(j),
            wrapped([2, 11, 20, 5, 14, 18, 22]),
        ]
    )
    b25 = steps(
        [
            wrapped([0, 4, 8, 12, 16, 1, 21, 17, 2, 6, 15]),
            [15, 19, 10, 14],
            wrapped([14, 18, 22, 13, 9, 5, 20, 11, 7, 3, 23]),
        ]
    )
    return [
        (24, 0, 9, s24),
        (25, 0, 7, s25),
        (25, 1, 37, b25),
        (37, 1, 7, omit([0, 1, 2, 31, 8, 9, 34, 35, 38, 17, 18])),
        (36, 2, 11, omit([0, 1, 2, 3, 32, 33, 34, 11, 36, 37, 38, 16])),
        (38, 2, 9, omit([0, 1, 2, 3, 32, 34, 35, 12, 37, 14])),
        (48, 2, 7, list(FULL)),
        (48, 3, 9, list(FULL)),
    ]


def prices(kept, origin=0):
    """Shortest distances in the two-sheeted parity cover."""
    d = [None] * (2 * N)
    d[origin] = 0
    queue = [origin]
    for v in queue:
        for i, y in NEAR[v % N]:
            if i not in kept:
                continue
            j = y + N * (v < N)
            if d[j] is None:
                d[j] = d[v] + 1
                queue.append(j)
    return d


def all_missing(kept, n):
    """Exploit translations for the complete board only."""
    full = len(kept) == 2 * N
    hist = Counter()
    for erased in combinations(kept, n):
        left = set(kept).difference(erased)
        for t in [0] if full else VERT:
            value = prices(left, t)[N + t]
            assert value is not None
            hist[value] += N if full else 1
    return dict(sorted(hist.items()))


def matching(k):
    def go(t, holes, free):
        if len(holes) == k:
            yield holes
            return
        i = (t & -t).bit_length() - 1
        rest = t ^ (1 << i)
        if free:
            yield from go(rest, holes, free - 1)
        for z, y in NEAR[i]:
            if rest & (1 << y):
                yield from go(rest ^ (1 << y), (*holes, z), free)

    yield from go((1 << N) - 1, (), N - 2 * k)


@lru_cache(maxsize=4)
def walks(bound):
    """All odd closed walks through this bound at zero, up to edge support."""
    masks = set()

    def go(x, l, mask):
        if l == 0:
            if x == 0:
                masks.add(mask)
            return
        if l == 1:
            edge = INDEX.get(tuple(sorted((x, 0))))
            if edge is not None:
                masks.add(mask | (1 << edge))
            return
        for z, y in NEAR[x]:
            go(y, l - 1, mask | (1 << z))

    for ell in range(1, bound + 1, 2):
        go(0, ell, 0)
    return tuple(sorted(masks, key=lambda x: (x.bit_count(), x)))


@lru_cache(maxsize=4)
def systems(bound):
    systems_at = []
    for v in VERT:
        sets = []
        ids = [0] * len(FULL)
        for j, m in enumerate(walks(bound)):
            row = []
            while m:
                z = (m & -m).bit_length() - 1
                i = (z // N) * N + (z + v) % N
                row.append(i)
                ids[i] |= 1 << j
                m &= m - 1
            sets.append(tuple(row))
        systems_at.append((sets, ids, (1 << len(sets)) - 1))
    return systems_at


def hit(table, holes, count):
    """Can erasures destroy every short odd walk at this vertex?"""
    paths, used, cand = table
    for z in holes:
        cand &= ~used[z]
    if not cand:
        return True
    for i in paths[(cand & -cand).bit_length() - 1]:
        t = cand & ~used[i]
        if not t:
            return True
        if count == 2:
            for j in paths[(t & -t).bit_length() - 1]:
                if not (t & ~used[j]):
                    return True
    return False


def exclude(k, loss, length):
    """Degree at least three forces the omitted edges to be a matching."""
    s = systems(length)
    count = 0
    loc = Counter()
    for choice in matching(k):
        count += 1
        j = next((v for v in VERT if hit(s[v], choice, loss)), None)
        assert j is not None, (choice, length, loss)
        loc[j] += 1
    return {
        "omissions": k,
        "loss": loss,
        "bound": length,
        "walk_supports": len(walks(length)),
        "tested": count,
        "first_failure": dict(sorted(loc.items())),
    }


def run():
    assert all(len(q) == 4 for q in NEAR)
    assert not walks(5)
    assert (11 * 11) % 12 == (3 * 11) % 16 == 1
    assert [gcd(2, n) for n in (12, 16)] == [2, 2]
    witnesses = []
    for count, lost, price, plan in designs():
        assert len(plan) == len(set(plan)) == count
        freq = all_missing(plan, lost)
        assert max(freq) == price, (plan, lost, freq)
        witnesses.append(
            {
                "installed": count,
                "failures": lost,
                "indices": plan,
                "cover_distances": freq,
            }
        )
    return {
        "vertices": N,
        "distances_are_twice_error_cost": True,
        "witnesses": witnesses,
        "exclusions": [exclude(12, 1, 7), exclude(12, 2, 9), exclude(11, 2, 9)],
        "failure_of_full": set_failure(),
    }


def set_failure():
    gone = [i for i, _ in NEAR[0]]
    assert prices(set(FULL).difference(gone))[N] is None
    return sorted(gone)
