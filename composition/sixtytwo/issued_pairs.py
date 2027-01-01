"""Reopen both final purchases before disclosure. Retain the first eleven physically."""

from collections import Counter, defaultdict
from functools import cache
from itertools import combinations

from ..fiftyseven.rightsets import read
from ..sixty.glue import link_paths
from ..sixty.sphere import signature, sphere
from ..sixtyone.issued_bridges import additional, fixed, inspect, lift, xors
from ..sixtyone.issued_lastcheck import selection
from ..sixtyone.issued_walks import complete
from ._write import emit

V = range(1, 15)


def entries(adj, D, z, R, labels, pairs):
    H = inspect(adj, D, z)[0]
    table = {}
    for h in H:
        for j, y in enumerate(fixed(adj, D, z, h)):
            g = signature(y, D)
            m = [j % 2 ^ (j // 2 * (k % 2)) for k in range(14)]
            for k, i in enumerate(h):
                a, b = h[k - 1], h[(k + 1) % 14]
                u = labels[i][g & z[i]]
                for key in [(i, a, b, m[k - 1], m[k]), (i, b, a, m[k], m[k - 1])]:
                    assert table.setdefault(key, u) == u
    M = (1 << (1 << 14)) - 1
    bits = [
        (M // ((1 << (2 << j)) - 1)) * (((1 << (1 << j)) - 1) << (1 << j))
        for j in range(14)
    ]
    P = H + additional(adj)
    words = []
    rows = []
    for h, g in enumerate(P):
        A = {i: {0: M} for i in V}
        for k, i in enumerate(g):
            q = defaultdict(int)
            for x in (0, 1):
                for y in (0, 1):
                    t = table[i, g[k - 1], g[(k + 1) % 14], x, y]
                    hit = (bits[k - 1] if x else M ^ bits[k - 1]) & (
                        bits[k] if y else M ^ bits[k]
                    )
                    for r, m in A[i].items():
                        q[t ^ r] |= hit & m
            A[i] = q
        ok = M
        for i, j in pairs:
            B = pairs[i, j]
            ok &= ~xors(
                v & w for s, v in A[i].items() for u, w in A[j].items() if s ^ u in B
            )
            if not ok:
                break
        assert all(
            sum(x.bit_count() for x in A[i].values()) == M.bit_count() for i in V
        )
        for t in selection(ok):
            words.append((h, t))
            rows.append(
                [0] + [next(s for s, v in A[i].items() if (v >> t) & 1) for i in V]
            )
    assert len(words) == {11: 16844, 12: 812}[len(R)]
    return P, words, rows


def run():
    adj, _, _, _, D, _, _, _, z = sphere()
    W = read("issued_twelve", 61)["prefix"][:11]
    R = [signature(t, D) for t in W]
    labels = {
        i: {
            xors(s & z[i] for j, s in enumerate(R[:8]) if a >> j & 1): a
            for a in range(256)
        }
        for i in V
    }
    H = {
        i: {labels[i][signature(y, D) & z[i]]: y for y in link_paths(adj, i)} for i in V
    }
    old = {i: [labels[i][y & z[i]] for y in R[8:]] for i in V}
    base = {i: xors(old[i]) ^ 255 for i in V}
    pairs = {}
    for i, j in combinations(V, 2):
        if j in adj[i]:
            continue
        L = {0}
        for a, b in zip(old[i], old[j], strict=True):
            L |= {t ^ a ^ b for t in L}
        pairs[i, j] = L
    P, words, Z = entries(adj, D, z, R, labels, pairs)
    n = len(Z)
    full = (1 << n) - 1
    seen = {i: defaultdict(int) for i in V}
    for r, A in enumerate(Z):
        for i in V:
            seen[i][A[i]] |= 1 << r
    cost = {}
    for i in V:
        D0 = {0: 0}
        for x in range(1, 9):
            for t in list(D0):
                for y in H[i]:
                    D0.setdefault(t ^ y, x)
            if len(D0) == 256:
                break
        assert max(D0.values()) <= 4
        for a in seen[i]:
            for d in (1, 2, 3, 4):
                cost[i, a, d] = xors(
                    v for b, v in seen[i].items() if D0[base[i] ^ a ^ b] >= d
                )
    rankdrops = {}
    for (i, j), L in pairs.items():
        U = defaultdict(int)
        B = [min(t ^ u for u in L) for t in range(256)]
        for t, A in enumerate(Z):
            U[B[A[i] ^ A[j]]] |= 1 << t
        rankdrops[i, j] = [U[B[q]] for q in range(256)]

    @cache
    def tails(i, t, k):
        if k == 0:
            return [()] if not t else []
        if not t:
            return []
        out = []
        for S in combinations(sorted(H[i]), k - 1):
            u = t ^ xors(S)
            if u in H[i] and (not S or u > S[-1]):
                out.append((*S, u))
        return out

    @cache
    def repair(i, j, x, y, a, b):
        W = list(pairs[i, j])
        # Projection after the early pair. The four late coordinates must be
        # nonzero and distinct there. Their forced sum is zero.
        S = {t ^ u for t in W for u in (0, x, y, x ^ y)}
        assert len(S) == 32
        C = [-1] * 256
        for h in range(256):
            if C[h] < 0:
                for t in S:
                    C[h ^ t] = h
        for k in (2, 1, 3, 0, 4):
            L = tails(i, a, k)
            if not L:
                continue
            R = tails(j, b, 4 - k)
            if not R:
                continue
            for A in L:
                q = {C[t] for t in A}
                if 0 in q or len(q) != len(A):
                    continue
                for B in R:
                    p = q | {C[t] for t in B}
                    if 0 not in p and len(p) == 4:
                        return A, B
        return None

    count = Counter()
    survivors = []
    hist = Counter()
    F = list(pairs)
    for r, A in enumerate(Z):
        Q = (full >> (r + 1)) << (r + 1)
        for i, j in F:
            Q &= ~rankdrops[i, j][A[i] ^ A[j]]
        count["rank"] += Q.bit_count()
        for i, j in F:
            Q &= ~(
                (cost[i, A[i], 3] & cost[j, A[j], 2])
                | (cost[j, A[j], 3] & cost[i, A[i], 2])
                | (cost[i, A[i], 4] & cost[j, A[j], 1])
                | (cost[j, A[j], 4] & cost[i, A[i], 1])
            )
            if not Q:
                break
        count["short"] += Q.bit_count()
        for u in selection(Q):
            B = Z[u]
            tails0 = []
            for l, (i, j) in enumerate(F):
                t = repair(
                    i,
                    j,
                    A[i] ^ A[j],
                    B[i] ^ B[j],
                    A[i] ^ B[i] ^ base[i],
                    A[j] ^ B[j] ^ base[j],
                )
                if t is None:
                    hist[l] += 1
                    break
                tails0.append([i, j, t])
            else:
                count["separated"] += 1
                survivors.append([words[r], words[u]])
                if len(survivors) <= 6:
                    J = R + [signature(lift(adj, P[y], m), D) for y, m in survivors[-1]]
                    for i, j, (U, L) in tails0:
                        extra = [signature(H[i][t], D) for t in U] + [
                            signature(H[j][t], D) for t in L
                        ]
                        assert complete([v & (z[i] | z[j]) for v in J + extra], 16)
    return {
        "size": n,
        "candidates": len(P),
        "counts": count,
        "hist": sorted(hist.items()),
        "survivors": survivors,
    }


if __name__ == "__main__":
    emit(run)
