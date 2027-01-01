"""Small punctured-square incidence tests, including deletion realizability."""

from collections import Counter
from itertools import combinations, product

from ._write import emit


def planes(X, n):
    return {
        frozenset(
            x
            for x in X
            if sum((a >> (2 * i) & y).bit_count() for i, y in enumerate(x)) % 2 == r
        )
        for a in range(1, 4**n)
        for r in (0, 1)
    }


def test():
    R = range(3)
    X = set(product(R, repeat=3))
    W = planes(X, 3)
    H = frozenset(product(range(2), R, R))
    assert H in W and len(W) == 126
    boxes = [set(product(*b)) for b in product(combinations(R, 2), repeat=3)]

    def keep(U):
        return [s for s in boxes if s <= U]

    counts = Counter((len(V), len(keep(V))) for V in W)
    j = Counter()
    for B in W - {H}:
        T = H & B
        L = keep(T)
        if len(T) >= 10:
            misses = min(len(T - P) for P in W if T - P)
            common = set.intersection(*L) if L else None
            j[
                len(B),
                len(T),
                len(L),
                misses,
                len(common) if common is not None else -1,
            ] += 1
    punctures = {P & Q & H for P, Q in combinations(W, 2)} - {frozenset()}
    hits = Counter()
    ex = {}
    for k in range(1, 6):
        for trial in combinations(sorted(H), k):
            S = frozenset(trial)
            if keep(H - S):
                continue
            if set().union(*(L for L in punctures if L <= S)) == S:
                hits[k, 1] += 1
                ex.setdefault(k, trial)
            else:
                hits[k, 0] += 1
    Y = set(product(R, repeat=2))
    E = frozenset(product(range(2), R))
    V = planes(Y, 2)
    cuts = {E & P for P in V} - {frozenset(), E}
    combos = Counter()
    for P, Q in combinations(cuts, 2):
        if not P & Q:
            combos[len(P | Q)] += 1
    return {
        "planes": [[*a, k] for a, k in sorted(counts.items())],
        "pairs": [[*a, k] for a, k in sorted(j.items())],
        "deletions": [[*a, k] for a, k in sorted(hits.items())],
        "first": ex[min(ex)],
        "small": [min(map(len, cuts)), sorted(combos.items())],
    }


def run():
    return test()


if __name__ == "__main__":
    emit(run)
