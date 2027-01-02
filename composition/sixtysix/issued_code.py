"""Common response blocks and the shared substitution obstruction."""

from collections import Counter
from itertools import combinations, permutations

from ..sixtyfive.rightsets_cycles import masks, read
from ._write import emit


def classes():
    D = read("issued", 66)
    groups = []
    for s in range(1, 64):
        if all(any(m & s == s for m, _ in T) for a, b, n, V, T, L in D["data"]):
            groups.append(s)
    cover = next(
        L
        for k in range(1, 7)
        for L in combinations(groups, k)
        if all(any(m >> j & 1 for m in L) for j in range(6))
    )
    return {
        "blocks": groups,
        "cover": cover,
        "separated": D["profiles"],
        "spare": Counter(str(i) for i, q, j, H in D["swaps"] if H is None),
    }


def cycles(clean):
    F = [t for t in masks() if not clean or t[3]]
    keys = sorted({(a, b) for a, b, *_ in F})
    R = Counter()
    for a, b, r, t, S in F:
        for k in (2, 3):
            for U in combinations(sorted(S), k):
                R[U] |= 1 << keys.index((a, b))
    L = []
    for G in combinations(range(6, 17), 5):
        for v in permutations(G[1:]):
            if v[0] > v[-1]:
                continue
            u = (G[0], *v)
            m = 0
            for i in range(5):
                m |= R[tuple(sorted([u[i], u[(i + 2) % 5], u[(i + 4) % 5]]))]
            L.append((m, sum(1 << j for j in u)))
    by = [
        sum(1 << i for i, (m, w) in enumerate(L) if m >> k & 1)
        for k in range(len(keys))
    ]

    def partners(m):
        q = (1 << len(L)) - 1
        while m and q:
            b = m & -m
            q &= ~by[b.bit_length() - 1]
            m ^= b
        return q

    fours = []
    for x in combinations(range(6, 17), 4):
        m = 0
        for p in combinations(x, 3):
            m |= R[p]
        fours.append(m)
    dual = [R[p] for p in combinations(range(6, 17), 2)]
    other = [
        sum(not (m & n) for m in g for n in h)
        for g, h in ((dual, dual), (dual, fours), (fours, fours))
    ] + [sum(partners(m).bit_count() for m in fours)]
    pairs = sum(partners(R[p]).bit_count() for p in combinations(range(6, 17), 2))
    hits = Counter()
    for i, (m, w) in enumerate(L):
        r = partners(m) & ((1 << i) - 1)
        while r:
            b = r & -r
            hits[(w & L[b.bit_length() - 1][1]).bit_count()] += 1
            r ^= b
    return {
        "n": len(F),
        "cycles": len(L),
        "other": other,
        "pairs": pairs,
        "overlap": sorted(hits.items()),
    }


def run():
    code = [0, 7, 25, 30]
    assert min((a ^ b).bit_count() for a, b in combinations(code, 2)) == 3
    return {
        "groups": classes(),
        "all": cycles(False),
        "clean": cycles(True),
        "warnings": code,
    }


if __name__ == "__main__":
    emit(run)
