"""Price two odd runs after splitting one ordinary path."""

from itertools import combinations, permutations
from math import comb, factorial

from ._write import emit


def odd(h, a):
    n = h + 1
    t = 2 * a + 1
    a + 1
    adjacent = [(i, i + 1) for i in range(2 * h - 1) if i + 1 != t]

    def cover(s):
        return all(i in s or j in s for i, j in adjacent)

    minimal = []
    for size in (h - 1, h, h + 1):
        minimal.append(
            [
                set(c)
                for c in combinations(range(2 * h), size)
                if cover(c) and not any(cover(set(c) - {i}) for i in c)
            ]
        )
    B = minimal[0][0]
    assert len(minimal[0]) == 1
    free = set(range(2 * h)) - B
    assert len(free) == n
    match = [(sorted(free)[i], sorted(free)[(i + 2) % n]) for i in range(n)]
    for x, y in match:
        assert not any(cover((B | {x, y}) - {i}) for i in B)
    extra = []
    for s in minimal[1]:
        t0 = next(
            x
            for x in sorted(set(range(2 * h)) - s)
            if all(not cover((s | {x}) - {i}) for i in s)
        )
        extra.append(sorted(s | {t0}))
    count = sum(map(len, minimal[1:])) * factorial(n) + (
        comb(h, 2) + h * n
    ) * factorial(n - 2)
    raw = [h, a, [len(v) for v in minimal], count]
    if h > 4:
        return raw
    # Lower certificates force distinct replies. Check upper coverage on
    # every physical assignment, folding positions of marks into indices.
    trials = {}
    for S in combinations(range(2 * h), n):
        if not cover(S):
            continue
        for L in permutations(range(n)):
            possibilities = set()
            P = dict(zip(S, L, strict=True))
            for fam in minimal:
                for s in fam:
                    if not s <= set(S):
                        continue
                    remaining = sorted(set(S) - s)
                    offer = tuple(sorted((k, P[k]) for k in s))
                    if (
                        len(remaining) == 2
                        and abs(P[remaining[0]] - P[remaining[1]]) == 1
                    ):
                        for k in remaining:
                            possibilities.add(tuple(sorted((*offer, (k, P[k])))))
                    else:
                        possibilities.add(offer)
            assert possibilities
            if len(possibilities) > 1:
                if any(
                    len(w) == n - 1 and {k for k, i in w} in minimal[1]
                    for w in possibilities
                ):
                    possibilities = {
                        min(
                            w
                            for w in possibilities
                            if len(w) == n - 1 and {k for k, i in w} in minimal[1]
                        )
                    }
                else:
                    possibilities = {
                        min(
                            possibilities,
                            key=lambda w: next(i for k, i in w if k in free),
                        )
                    }
            trials[next(iter(possibilities))] = 1
    assert len(trials) == count
    return [*raw, match, extra, len(trials)]


def run():
    return [odd(h, a) for h in range(3, 8) for a in range(h)]


if __name__ == "__main__":
    emit(run)
