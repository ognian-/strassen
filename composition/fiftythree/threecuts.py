"""Classify every three-date, three-price availability table in one price chamber."""

from itertools import combinations, product

from ._cut import table


def starts(X):
    V = [x & ~y for x, y in zip(X, (0, *X))]
    return tuple(sum((z & mask).bit_count() for z in V) for mask in (7, 6, 4))


def run(times, inputs):
    # Reordering labels so 0 < price[1] <= price[2] <= price[4] covers
    # every positive tariff, including the boundary equalities.
    single = [
        (n, set(G))
        for k in range(1, 4)
        for G in combinations([1, 2, 4], k)
        for n in range(1, k + 1)
    ]
    count = pairs = profiles = 0
    misses = []
    for S in product(single, repeat=3):
        F = set()
        V = set()
        for X, Y in product(product(*table(S, 0)), product(*table(S, 1))):
            a = tuple(i + j for i, j in zip(starts(X), starts(Y)))
            F.add(a)
            if all(not y & ~x for x, y in zip(X, Y)):
                V.add(a)
            pairs += 1
        for a in sorted(F):
            if not any(all(j <= i for i, j in zip(a, b)) for b in V):
                misses.append([[(n, sum(A)) for n, A in S], a, sorted(V)])
        profiles += len(F)
        count += 1
    assert len(misses) == 2
    return {"count": count, "pairs": pairs, "profiles": profiles, "misses": misses}
