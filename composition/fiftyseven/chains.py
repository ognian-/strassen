"""Straight addition and signed addition of one fixed step."""

from itertools import combinations_with_replacement


def levels(signed, limit):
    found = {1: (1,)}
    frontier = {(1,): (1,)}
    sizes = []
    for i in range(1, limit + 1):
        fresh = {}
        sizes.append(len(frontier))
        for pool, word in frontier.items():
            options = set()
            for a, b in combinations_with_replacement(pool, 2):
                options.add(a + b)
                if signed:
                    options.add(b - a)
            options.difference_update(pool)
            options.discard(0)
            for x in sorted(options):
                if not signed and x < pool[-1]:
                    continue
                new = word + (x,)
                found.setdefault(x, new)
                if i < limit:
                    fresh.setdefault(tuple(sorted(new)), new)
        frontier = fresh
    return sizes, found


def run(times, inputs):
    result = []
    primes = [q for q in range(3, 130, 2) if all(q % j for j in range(2, q))]
    for signed in (False, True):
        sizes, F = levels(signed, 8)
        out = []
        for p in primes:
            first = min(
                (c for h, c in F.items() if not h % p),
                key=lambda c: (len(c), c[-1]),
                default=None,
            )
            out.append([p, F.get(p), first])
        result.append(
            {
                "signed": signed,
                "sizes": sizes,
                "values": out,
                "counts": [sum(len(x) == k for x in F.values()) for k in range(1, 10)],
            }
        )
    return result
