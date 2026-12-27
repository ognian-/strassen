"""Six axes. Label sets are stored as low-to-high bit masks."""

from itertools import combinations, permutations

E = tuple(x for x in range(64) if x.bit_count() == 2)
T = tuple(x for x in range(64) if x.bit_count() == 3)
Q = tuple(x for x in range(64) if x.bit_count() >= 2)
P = (
    ((),)
    + tuple((x,) for x in E + T)
    + tuple((a, b) for a, b in combinations(E, 2) if not a & b)
)
assert len(P) == 81
groups = tuple(
    tuple(sum(1 << p[j] for j in range(6) if x >> j & 1) for x in range(64))
    for p in permutations(range(6))
)


def board(exact):
    pats = P[16:] if exact else P
    yes = {
        k: sum(
            1 << j
            for j, p in enumerate(pats)
            if any((e & k).bit_count() >= 2 for e in p)
        )
        for k in Q
    }
    return pats, yes


def labelled(panel):
    return {tuple(sorted(g[x] for x in panel)) for g in groups}
