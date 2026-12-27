"""Minimum supports for ordered crossings, one-based site numbers."""

from collections import defaultdict
from functools import cache
from itertools import combinations, pairwise

from ..liv_pilot.flows import cyclic, lags, point
from ..liv_pilot.punctures import (
    balanced,
    cells,
    necklace,
    ordered,
    ray_reader,
    spatial,
    third,
)


def pack(n):
    E = list(cells(n))
    inner = [i for i, (p, u, r, o) in enumerate(E, 1) if r < n]
    full = list(range(1, 6 * n * n + 1))
    first = [i for i, (p, u, r, o) in enumerate(E, 1) if not o]
    read = ray_reader(n, [p for p, *_ in E])
    R = []
    for p in balanced(n):
        L = spatial(p)
        w = read(L)
        s, k = ordered(w)
        q = third(s, k)
        P = lags(tuple(point(d + 1) for d in p))
        E = tuple(sorted(L))
        J = list(pairwise(p + (p[0],)))
        R.append(
            {
                "word": p,
                "edge": E,
                "free": necklace(L),
                "marked": tuple(b for a, b in L),
                "power": P,
                "period": cyclic(P),
                "both": (E, P),
                "turns": tuple(J.count((a, b)) for a in (1, 3, 6) for b in (1, 3, 6)),
                "field": s,
                "K": k,
                "Q": q,
            }
        )
    return R, inner, first, full


def pairs(R, t, known):
    T = defaultdict(list)
    for i, r in enumerate(R):
        T[r[known]].append(i)
    for S in T.values():
        for i, j in combinations(S, 2):
            if R[i][t] != R[j][t]:
                yield i, j


def cuts(R, a, b, h):
    A = R[a]
    B = R[b]
    x = {i for i, u in A["field"] ^ B["field"]}
    d = [(i,) for i in x]
    d.extend(H for H, c in A[h] ^ B[h] if not x.intersection(H))
    return tuple(map(frozenset, d))


def ids(m):
    while m:
        a = m & -m
        yield a.bit_length()
        m ^= a


def mask(I):
    m = 0
    for i in I:
        m |= 1 << (i - 1)
    return m


def minimal(L):
    out = []
    for a in sorted(set(L), key=lambda j: (j.bit_count(), j)):
        if not any(t & a == t for t in out):
            out.append(a)
    return out


@cache
def blockers(S):
    A = [0]
    for e in S:
        A = minimal(
            [a for a in A if a & e]
            + [a | 1 << (j - 1) for a in A if not a & e for j in ids(e)]
        )
    return A


def conflict(R, i, j, key):
    return sum(
        1 << p
        for p, (x, y) in enumerate(zip(R[i][key], R[j][key], strict=True))
        if x != y
    )


def cover(sets):
    """Minimum installed set intersecting each obligation."""
    if 0 in sets:
        return None

    @cache
    def best(A):
        if not A:
            return 0
        lead = A[0]
        return min(
            (
                v | best(tuple(m for m in A if not v & m))
                for i in ids(lead)
                for v in (1 << (i - 1),)
            ),
            key=lambda j: (j.bit_count(), j),
        )

    ans = best(tuple(minimal(sets)))
    best.cache_clear()
    assert all(x & ans for x in sets)
    return list(ids(ans))


def component(B):
    parts = []
    for a in B:
        x = a
        for g in parts:
            if a & g:
                x |= g
        parts = [g for g in parts if not g & a] + [x]
    return sorted(parts)


def fault_price(B):
    from itertools import product

    rows = []
    for site in component(B):
        H = [v for v in B if site & v]
        assert max(x.bit_count() for x in H) <= 2 and site.bit_count() <= 6
        best = []
        for a in range(1, 5):
            n = 100
            count = 0
            for w in product(range(a + 1), repeat=site.bit_count()):
                c = sum(w)
                if c > n:
                    continue
                M = dict(zip(ids(site), w, strict=True))
                if all(sum(M[i] for i in ids(g)) >= a for g in H):
                    if c < n:
                        n = c
                        count = 0
                    count += 1
            best.append([n, count])
        rows.append([list(ids(site)), len(H), best])
    return rows
