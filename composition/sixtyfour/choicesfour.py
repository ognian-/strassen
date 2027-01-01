"""Minimum alphabets for assignments on four odd runs of slots."""

from itertools import combinations, combinations_with_replacement, permutations
from math import comb, factorial

from ._write import emit


def trial(runs):
    n = sum(runs) // 2 + 1
    slots = set(range(sum(runs)))
    cuts = [sum(runs[:i]) for i in range(1, 4)]
    edges = [{i, i + 1} for i in range(sum(runs) - 1) if i + 1 not in cuts]

    def cover(s):
        return all(s & e for e in edges)

    small = [
        set(c)
        for k in range(n - 3, n + 1)
        for c in combinations(sorted(slots), k)
        if cover(set(c)) and all(not cover(set(c) - {x}) for x in c)
    ]
    hist = [sum(len(s) == n - j for s in small) for j in range(4)]
    assert hist[-1] == 1
    plans = []
    count = 0
    for s in small:
        r = n - len(s)

        def force(q, selected=s):
            return all(not cover((selected | set(q)) - {x}) for x in selected)

        L = sorted(x for x in slots - s if force([x]))
        if r == 0 or r == 1:
            assert len(L) >= r
            fee = factorial(n)
        else:
            assert len(L) >= 3
            k = 1 if len(L) == 3 else 2
            assert all(force([x, L[(i + k) % len(L)]]) for i, x in enumerate(L))
            if r == 3:
                assert len(L) == n + 1
                assert all(
                    any(
                        force(q)
                        for q in combinations(L, 3)
                        if {x, L[(i + k) % len(L)]} <= set(q)
                    )
                    for i, x in enumerate(L)
                )
            independent = comb(n - r + 1, r)
            fee = factorial(n - r) * (independent + (comb(n, r) - independent) * len(L))
        count += fee
        plans.append((sorted(s), L))
    used = set()
    trials = 0
    if n <= 5:
        for c in combinations(sorted(slots), n):
            if not cover(set(c)):
                continue
            menu = [(s, L) for s, L in plans if set(s) <= set(c)]
            for perm in permutations(range(n)):
                pos = dict(zip(perm, c))
                places = dict(zip(c, perm))
                trials += 1
                for s, L in menu:
                    R = set(c) - set(s)
                    left = sorted(places[x] for x in R)
                    adj = [x for x in left if x + 1 in left]
                    terms = [(x, places[x]) for x in s]
                    if adj:
                        j = adj[-1]
                        x = pos[j]
                        if x not in L:
                            continue
                        terms.append((x, j))
                    used.add(tuple(sorted(terms)))
                    break
                else:
                    raise AssertionError
        assert len(used) == count
    return [runs, hist, count, trials, plans]


def run():
    return [
        trial(s)
        for s in combinations_with_replacement(range(1, 12, 2), 4)
        if sum(s) <= 14
    ]


if __name__ == "__main__":
    emit(run)
