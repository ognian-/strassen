"""Two counts on the measured survivor sets. Include unions meeting all five domains."""

from functools import cache
from itertools import combinations

import numpy as np

from ..fiftythree.countcodes import build, reply
from ..fiftytwo.witness import domain

FULL = (1 << 153) - 1
SITES = [3 << (2 * j) for j in range(5)]


@cache
def subs(X):
    v = X
    r = []
    while True:
        r.append(v)
        if not v:
            return tuple(reversed(r))
        v = (v - 1) & X


def relation(game):
    states, w, cap, q, goals = game
    live = [(1 << i, x) for i, x in enumerate(states) if q >> i & 1]
    obs = {}
    Z = []
    for u in range(w):
        R = {}
        for h, x in live:
            k = (u & x).bit_count()
            R[k] = R.get(k, 0) | h
        Z.append(obs.setdefault(tuple(sorted(R.values())), (len(obs), u))[0])

    @cache
    def allowed(v, k):
        return (
            not v or k > 0 and any(allowed(v & ~g, k - 1) for g in goals if g & v & -v)
        )

    H = np.eye(len(obs), dtype=np.uint32)
    R = list(obs)
    for i, U in enumerate(R):
        for j in range(i + 1):
            V = R[j]
            H[i, j] = H[j, i] = all(allowed(x & y, cap) for x in U for y in V)
    return H[np.ix_(Z, Z)], len(R)


@cache
def table():
    games = build()
    K = sorted(games)
    E = list(combinations(K, 2))
    F = np.zeros((1024, 1024), dtype=np.uint32)
    size = []
    for k, i in enumerate(K):
        Z, n = relation(games[i])
        F |= Z << k
        size.append(n)
    np.fill_diagonal(F, 0)

    def pack(g):
        return sum(
            1 << j
            for j, (a, b) in enumerate(combinations(range(18), 2))
            if g >> a & g >> b & 1
        )

    U = {int(g): pack(int(g)) for g in np.unique(F)}
    codes = list(U.values())
    A = [[U[x] for x in row] for row in F.tolist()]
    Q = sorted(set(codes) - {0})
    sig = [sum(1 << j for j, v in enumerate(Q) if v >> i & 1) for i in range(len(E))]
    hard = [
        i
        for i, v in enumerate(sig)
        if i == sig.index(v) and not any(w != v and w & v == w for w in sig)
    ]
    assert len(set(sig)) == 21 and len(hard) == 10
    return K, E, A, hard, size


@cache
def effects():
    # A row gives all client pairs served by a fixed first observation
    # and some second mask contained in the column's stock.
    W = [r[:] for r in table()[2]]
    for r in W:
        for i in range(10):
            bit = 1 << i
            for j in range(1024):
                if j & bit:
                    r[j] |= r[j ^ bit]
    return W


def losses(k):
    if isinstance(k, tuple):
        return [v for i in k for v in losses(i)]
    return [sum(R) for R in combinations(SITES, k)]


def options(X, k, clip):
    W = effects()
    B = [X & ~D for D in losses(k)]
    Q = {}
    for u in subs(X):
        a = FULL
        for L in B:
            a &= W[u & L if clip else u][L]
        if a:
            Q[u] = a
    return Q


def small():
    return sum(1 << h for h in table()[3])


def least(M, Q):
    # When several worst types are substituted, every easier client
    # inherits a single designated type, including every loss branch.
    I = 0
    for v in Q.values():
        I |= v
    if I & M != M:
        return None
    L = {}
    for u, v in Q.items():
        L.setdefault(v & M, u)

    @cache
    def best(R):
        if not R:
            return ()
        return min(
            ((u, *best(R & ~v)) for v, u in L.items() if v & R & -R),
            key=lambda x: (len(x), x),
        )

    return best(M)


def share(u, v):
    return domain(u) & domain(v), domain(u & v)


def answers(u, v):
    return reply(u, v, 0), reply(u, v, 1)
