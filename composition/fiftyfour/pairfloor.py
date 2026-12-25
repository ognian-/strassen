"""Can a different RDIC group win by touching two predecessor addresses?"""

from collections import Counter, defaultdict
from itertools import combinations
from time import perf_counter

from ._components import pieces, subset
from ._rdic import Catalogue, Trial, paint
from .rdic import SPECIAL


def solve(v):
    buckets = defaultdict(list)
    for i, (a, p, d, key) in enumerate(v.trials):
        buckets[a].append((i, key[0]))
    n = Counter({"same": sum(len(B) * (len(B) - 1) // 2 for B in buckets.values())})
    minimum = 0
    winner = []
    for a, b in combinations(buckets, 2):
        N = len(buckets[a]) * len(buckets[b])
        if not v.cone[a] & v.cone[b]:
            n["separate"] += N
            continue
        # Both patch sites themselves only pay the nonnegative local
        # deltas. Only common or separate descendants could fall to zero.
        top = sum(v.base[t] for t in (v.cone[a] | v.cone[b]) - {a, b})
        if top < 3:
            n["bounded"] += N
            continue
        for i, x in buckets[a]:
            for j, y in buckets[b]:
                if top - x - y < 3:
                    n["bounded"] += 1
                    continue
                z = v.evaluate((i, j), require_same=True)
                if z is None:
                    n["changed"] += 1
                else:
                    n["exact"] += 1
                    assert z[0] == v.extra
                    if z[1] - v.bill < minimum:
                        minimum = z[1] - v.bill
                        winner = [i, j]
    assert sum(n.values()) == len(v.trials) * (len(v.trials) - 1) // 2
    return n, minimum, winner


def run(times, inputs):
    paint.cache_clear()
    cat = Catalogue(times)
    groups = []
    for src, g, mx, rank in pieces(cat):
        if tuple(g) == SPECIAL:
            continue
        t = perf_counter()
        counts = Counter()
        winners = []
        for s in subset(g):
            v = Trial(src, s)
            n, b, w = solve(v)
            counts.update(n)
            if b < 0:
                winners.append([s, b, w])
        groups.append([g, sorted(counts.items()), winners])
        times[str(g[0])] = perf_counter() - t
    return groups
