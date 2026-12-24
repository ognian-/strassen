"""Test online admission and payload-limited eviction on disjoint error sizes."""

from collections import Counter
from itertools import combinations
from time import perf_counter

from ..fortysix.boxes import basis
from .common import past


def run(times, inputs):
    base = past(45, "boxes4")
    target = set(base["singletons"] + base["corrections"])
    stream = [[], []]
    family = []

    def test(S):
        return (
            len(
                basis(
                    [
                        x
                        for x in S
                        if x and len({x >> j & 15 for j in range(0, 16, 4)} - {0}) == 1
                    ]
                )
            )
            == 16
        )

    for d in range(4):
        for errors in combinations(range(64), d):
            for k in range(3):
                r = [0] * 4
                for z in target.symmetric_difference(errors):
                    a = ((z >> 2 * k) | (z << (6 - 2 * k))) & 63
                    r[a & 3] ^= 1 << (a >> 2)
                S = basis(r)
                if len(S) != 16:
                    continue
                stream[int(d == 3)].append(S)
                if d == 3:
                    family.append([len(target.intersection(errors)), k])
                if not test(S):
                    break
    from collections import OrderedDict
    from struct import pack

    train, held = stream

    def key(S):
        return pack("<16H", *sorted(S))

    training = list(map(key, train))
    prior = set(training)

    def fit(keys, limit):
        # A bounded frequent-items table. Keys take 32 bytes, tallies four.
        if not limit:
            return {}
        counts = {}
        for u in keys:
            if u in counts or len(counts) < limit:
                counts[u] = counts.get(u, 0) + 1
            else:
                counts = {x: c - 1 for x, c in counts.items() if c > 1}
        return counts

    def simulate(K, cap, rule, oracle=None):
        size, which, threshold = rule
        bank = [OrderedDict(), OrderedDict()]
        start = perf_counter()
        D = fit(K, size)
        fee = 36 * size
        available = (cap - fee) // 41
        fees = perf_counter() - start
        parts = (
            (available, 0)
            if which != "reserve"
            else (available * 3 // 4, available - available * 3 // 4)
        )
        counts = Counter()
        L = K if oracle is None else oracle[0]
        start = perf_counter()
        hits = []
        for j, u in enumerate(L):
            known = D.get(u, 0) >= threshold
            i = int(which == "reserve" and known)
            cache = bank[i]
            if u in cache:
                y = cache.pop(u)
                cache[u] = y
                hits.append(j)
            else:
                y = True if oracle is None else test(held[j])
                if known or which != "only":
                    cache[u] = y
                    if len(cache) > parts[i]:
                        cache.popitem(last=False)
                        counts["evict"] += 1
                else:
                    counts["bypass"] += 1
            if oracle is not None:
                assert y == oracle[1][j]
        assert sum(map(len, bank)) * 41 + fee <= cap
        return [
            len(hits),
            fee,
            len(D),
            dict(counts),
            fees,
            perf_counter() - start,
            hits,
        ]

    # Fit on the training sequence only, counting its second-pass hits.
    policies = []
    for cap in [4096, 16384, 32768]:
        curves = []
        for size in (0, cap // 144, cap // 72, 3 * cap // 144):
            for mode in ["all"] if not size else ["only", "reserve"]:
                for t in (1, 2) if size else (1,):
                    rule = (size, mode, t)
                    curves.append([rule, simulate(training, cap, rule)[0]])
        best = max(curves, key=lambda v: v[1])
        policies.append([cap, curves, best[0]])
    start = perf_counter()
    keys = list(map(key, held))
    truth = list(map(test, held))
    direct = perf_counter() - start

    def counts(indices):
        return sorted(
            Counter((*family[j], int(keys[j] in prior)) for j in indices).items()
        )

    results = []
    for cap, curves, winner in policies:
        trials = []
        for rule in dict.fromkeys(
            (winner, (0, "all", 1), (cap // 72, "only", 2), (cap // 72, "reserve", 1))
        ):
            *v, hits = simulate(training, cap, rule, (keys, truth))
            trials.append([rule, v, counts(hits)])
        results.append([cap, curves, winner, trials])
    return {
        "train": len(prior),
        "distinct": [len(set(keys) & prior), len(set(keys) - prior)],
        "families": counts(range(len(keys))),
        "seconds": direct,
        "prices": results,
    }
