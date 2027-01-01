"""Pay the disputed ninth parent on every subset, and send a private triple back."""

from collections import Counter
from itertools import combinations as choose
from itertools import product

from ..fiftyeight.paired import labels
from ..fiftynine._triangle import eligible
from ..sixtyone.observations_triangles import replay
from ._write import emit
from .observations_replay import box, children, nonzero, own, past, unique


def compress(A):
    return [" ".join(map(labels, row)) for row in A]


def menus(p, M, m):
    L = []
    for row in own(p, M, m):
        L.append({1 << i | C for i, k in row for C in (L[k] if k is not None else [0])})
    return sorted(L[-1])


def failures(Z):
    good = [k for k in Z if Z[k]]
    bad = [k for k in Z if not Z[k]]
    pairs = [tuple(sorted((x, y))) for x, y in choose(good, 2) if not Z[x] & Z[y]]
    triples = [
        (x, y, z)
        for x, y, z in choose(good, 3)
        if Z[x] & Z[y] and Z[x] & Z[z] and Z[y] & Z[z] and not Z[x] & Z[y] & Z[z]
    ]
    return [len(bad), len(pairs), len(triples), triples[:1]]


def test(p, M, m, A, needs):
    W = menus(p, M, m)
    visits = [0] * 64
    for i, w in enumerate(W):
        for t in nonzero(w):
            visits[t] |= 1 << i
    D = {}
    for r in nonzero(needs):
        h = 0
        for t, F in enumerate(children(p)):
            if F >> r & 1:
                h |= visits[t]
        D[r] = h
    S = failures(D)
    triple = []
    if S[-1]:
        T = S[-1][0]
        for x, y in choose(T, 2):
            c = next(nonzero(D[x] & D[y]))
            triple.append([x, y, list(nonzero(W[c]))])
    return [len(W), len(D), S, failures({t: visits[t] for t in A}), triple]


def history():
    # Build actual size-zero through size-six queries, including the whole plane.
    X = [sum(1 << j for j in c) for c in ((0, 1, 2), (0, 3, 4), (1, 3, 5))]
    F = []
    for z in range(64):
        if z == 63:
            A = [i for i in range(64) if i.bit_count() == 3 and i not in X]
        else:
            A = [
                i
                for i in range(64)
                if i.bit_count() == 2
                and i & ~z == 0
                and all(i & ~u or not u & ~z for u in X)
            ]
            if not A:
                A = [1 << i for i in nonzero(z)] or [0]
        F.append(A)
    return {
        i: sum(1 << z for z, A in enumerate(F) if any(i & t == 0 for t in A))
        for i in range(64)
        if i.bit_count() == 3
    }


def check(K, H):
    C = [Counter() for _ in range(3)]
    for j, w in enumerate(K):
        for i, k in enumerate(w):
            for r in nonzero(H[k]):
                C[i][r] |= 1 << j
    assert all(len(t) == 64 for t in C)
    h = Counter()
    for a, b in product(C[0].values(), C[1].values()):
        h[a & b] += 1
    counts = Counter()
    for a, m in h.items():
        for b in C[2].values():
            counts[(a & b).bit_count()] += m
    assert sum(counts.values()) == 64**3 and not counts[0]
    return sorted(counts.items())


def run():
    T = past(59, "nine")["other"]
    P = past(64, "observations_duties")["records"]
    H = history()
    out = []
    for j, k, B, a, _, R in P:
        if not a:
            continue
        P = tuple(map(tuple, T[j][1]))
        D = T[j][2]
        M = unique(P)
        (s,) = [i for i in range(9) if D[i] < B[i]]
        choices = [list(product(*(eligible[v] for v in p))) for p in P]
        W = [[choices[i][u] for u in row] for i, row in enumerate(R)]
        assert all(
            all(x & y == x for x, y in zip(p, w, strict=True))
            for p, group in zip(P, W, strict=True)
            for w in group
        )
        K = [t for group in W for t in group]
        assert len(set(K)) == len(K) == 49
        hits = [box(t) for t in K]
        levels = Counter(sum(h >> r & 1 for h in hits) for r in range(729))
        assert not levels[0]
        unique_j = unique(K)
        support = [(h & unique_j).bit_count() for h in hits]
        assert min(support) > 0
        needs = ~M & ((1 << 729) - 1)
        for i, L in enumerate(W):
            if i != s:
                for t in L:
                    needs &= ~box(t)
        out.append(
            {
                "owner": [j, s],
                "list": compress(P),
                "children": list(map(compress, W)),
                "lines": sorted(levels.items()),
                "actual": check(K, H),
                "personal": support,
                "claims": test(P[s], M, D[s], R[s], needs),
            }
        )
    return {
        "solutions": out,
        "controls": replay(),
        "optional": past(63, "observations_optional")["counts"],
    }


if __name__ == "__main__":
    emit(run)
