"""Independent components of the redirect polynomial. One live toggle at a time."""

from collections import Counter
from functools import cache
from itertools import combinations
from math import comb, prod

from ._dispatch import ARMS, QUOTA, legal


def components(p):
    groups = {q: {q} for q in p.parts}
    for Q, S, v in p.terms:
        if len(Q) > 1:
            U = set.union(*(groups[q] for q in Q))
            for q in U:
                groups[q] = U
    return sorted({tuple(sorted(u)) for u in groups.values()})


def groups(C):
    for k in range(min(len(C), 4) + 1):
        for K in combinations(C, k):
            if legal(K):
                yield K


def losses(p, K):
    """Count every setting by saving and worst one-bit damage in one component."""
    active = p.active(K)
    signs = []
    flags = Counter()
    for Q, S, v in p.terms:
        if Q <= set(K):
            for r in S:
                flags[r] |= 1 << len(signs)
            signs.append(v)

    @cache
    def score(B):
        return sum(v for i, v in enumerate(signs) if B >> i & 1)

    full = (1 << len(signs)) - 1
    # Surviving monomials after all zero positions have been set.
    B = Counter({full: 1 << (len(active) - len(flags))})
    for Z, m in Counter(flags.values()).items():
        H = B.copy()
        for w, count in B.items():
            H[w & ~Z] += count * ((1 << m) - 1)
        B = H
    C = Counter()
    losses = None
    for w, count in B.items():
        # A clear bit only increases credit if turned on. Every bit
        # appearing in a surviving term is set. Count its net damage,
        # including the signed triple corrections.
        L = sorted((score(w & v) for v in flags.values()), reverse=True)
        assert not L or L[-1] >= 0
        C[score(w), max(L, default=0)] += count
        if w == full:
            losses = (score(w), tuple(z for z in L if z))
    score.cache_clear()
    assert sum(C.values()) == 1 << len(active)
    assert losses is not None
    return C, losses


def spectrum(p):
    counts = Counter({((0, 0, 0), 0, 0): 1})
    keys = {((0, 0, 0), 0, ()): (1, ())}
    comps = components(p)
    for G in comps:
        local = Counter()
        L = []
        for K in groups(G):
            e = tuple(sum(a == t for a, j in K) for t in ARMS)
            H, (s, damage) = losses(p, K)
            for (g, w), n in H.items():
                local[e, g, w] += n
            L.append((e, s, damage, K))
        P = Counter()
        for (u, s, x), n in counts.items():
            for (v, t, y), m in local.items():
                a = tuple(i + j for i, j in zip(u, v, strict=True))
                if all(i <= j for i, j in zip(a, QUOTA, strict=True)):
                    P[a, s + t, max(x, y)] += m * n
        counts = P
        J = {}
        for (u, s, x), (n, h) in keys.items():
            for v, t, y, K in L:
                a = tuple(i + j for i, j in zip(u, v, strict=True))
                if all(i <= j for i, j in zip(a, QUOTA, strict=True)):
                    k = (a, s + t, tuple(sorted(x + y, reverse=True)))
                    prior, old = J.get(k, (0, h + K))
                    J[k] = (prior + n, min(h + K, old))
        keys = J
    C = sorted((p.base - s, w, n) for (a, s, w), n in counts.items() if a == QUOTA)
    Z = sorted(
        (p.base - s, w, n, tuple(sorted(h)))
        for (a, s, w), (n, h) in keys.items()
        if a == QUOTA
    )
    T = [[len(p.incoming[q]) for q in p.parts if q[0] == t] for t in ARMS]
    both = list(zip(T, QUOTA, strict=True))
    assert sum(row[2] for row in C) == prod(
        sum(1 << sum(v) for v in combinations(L, k)) for L, k in both
    )
    assert sum(row[2] for row in Z) == prod(comb(len(L), k) for L, k in both)
    return C, Z, [g for g in comps if len(g) > 1]
