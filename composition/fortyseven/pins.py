"""One rooted triplet and exact counting of first-encounter menu classes."""

from itertools import combinations
from math import comb

from ..fortyfive.pins import cover, packs
from .common import get, past


def run(times, inputs):
    z = past(43, "pins")
    A = [[set(t[1]) for t in p["trees"]] for p in z.values()]
    B = [[set(t[1]) for t in s] for s in past(44, "pins")["trees"]]
    groups = A + B

    def answer(g, t):
        i, j, k = t
        return any(x & i and x & j and not x & k for x in g)

    # A and B have different leaf sets. Clade tests on absent leaves
    # are false. Choose three present on each offending tree.
    bad = [(u, v) for g in groups for u, v in combinations(g, 2) if len(u ^ v) < 3]
    assert len(bad) == 2
    u, v = bad[0]
    bits = set.union(
        *[{1 << j for j in range(x.bit_length()) if x >> j & 1} for x in u | v]
    )
    trip = next(
        (i, j, k)
        for i, j in combinations(sorted(bits), 2)
        for k in sorted(bits - {i, j})
        if all(answer(x, (i, j, k)) != answer(y, (i, j, k)) for x, y in bad)
    )
    augmented = [[g | ({-1} if answer(g, trip) else set()) for g in H] for H in groups]
    proof = cover(augmented, 3)
    F = [set(g[:-1]) for _, v in packs()["packs"] for _, g in v]
    plan = past(41, "readers")["plan"]
    T = set(get("pins")["best"][3])
    P = {x for x, *_ in plan}

    def trace(G):
        seen = set()
        work = 0
        log = []
        single = set()
        from collections import Counter

        cnt = Counter(x for g in G for x in g)
        for j, (x, *_) in enumerate(plan):
            new = sorted({i for i, g in enumerate(G) if x in g} - seen)
            if j + len(new) > 83:
                return
            for i in new[:-1]:
                if not any(cnt[v] == 1 for v in G[i]):
                    return
                single.add(i)
            work += max(0, len(new) - 1)
            seen.update(new)
            if 73 in new:
                log.append([j, new])
        return seen, work, log, 73 in single

    seen = trace(F)[0]

    def menus(G, i):
        lo, hi = next((a, b) for a, b in [(0, 83), (83, 163), (163, 224)] if a <= i < b)
        allowed = T - (set.union(*G[lo:hi]) - G[i])
        private = allowed - P - set.union(*(g for j, g in enumerate(G) if j != i))
        special = sorted(allowed - private)
        for k in range(min(16, len(special)) + 1):
            for sub in combinations(special, k):
                n = comb(len(private), 16 - k)
                if n:
                    yield n, set(sub) | set(sorted(private)[: 16 - k])

    trials = []
    for n, g in menus(F, 73):
        G = F[:73] + [g] + F[74:]
        r = trace(G)
        trials.append([n, sorted(g), r[1:] if r and seen <= r[0] else None])
    # Couple a second replacement from the same tied tree in this region.
    both = []
    for n, g, ok in trials:
        if not ok:
            continue
        G = F[:73] + [set(g)] + F[74:]
        for j in range(83):
            if j == 73:
                continue
            for size, h in menus(G, j):
                r = trace(G[:j] + [h] + G[j + 1 :])
                if r and seen <= r[0]:
                    both.append([j, size, r[1:]])
    return dict(trip=trip, proof=proof, trials=trials, both=both)
