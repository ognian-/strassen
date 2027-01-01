"""One edited assignment, concealed through final seating. No new prefix rewrites."""

from collections import Counter
from functools import cache, reduce
from itertools import combinations, combinations_with_replacement
from operator import or_

from ..sixtythree import issued_warning
from ..sixtythree.issued_wide import MASKS, Board, masks, read
from ._write import emit


def trial(B, entry, K):
    roots = B.first.copy()
    for t, i in entry["changes"]:
        roots[t] = i
    rows = [{t for t, j in enumerate(roots) if j == i} for i in range(16)]
    W = tuple(B.allowed(P) for P in rows)
    assert list(map(list, W)) == entry["allowed"]
    F = [tuple(masks(v)) for v in entry["groups"]]
    amounts = [B.index.count(c) for c in range(6)]

    @cache
    def fees(A):
        if any(not t or not all(t) for t in A):
            return None
        return sum(
            m * min(sum(not bool(A[t][c] & s) for t in g) for s in (1, 2, 4))
            for c, m in enumerate(amounts)
            for g in F
        )

    assert fees(W) == K

    @cache
    def out(a, t):
        return B.allowed(rows[a] - {t})

    def incoming(t):
        return tuple(t if f[t] else 0 for f in B.free)

    def place(V):
        if any(not f[r] for f, r in zip(B.free, V, strict=True)):
            return None
        return tuple(B.tables[c][V[k]] for c, k in enumerate(B.active))

    def join(U, V):
        return tuple(x | y for x, y in zip(U, V, strict=True))

    def patch(changes):
        return tuple(changes.get(i, r) for i, r in enumerate(W))

    groups = [{} for _ in range(16)]
    valid = Counter()
    for i, Y in enumerate(rows):
        L = tuple(reduce(or_, (t for t in Y if f[t]), 0) for f in B.free)
        assert place(L) == W[i]
        for t in MASKS:
            j = roots[t]
            if j == i or not B.options[t] >> i & 1:
                continue
            R = join(L, incoming(t))
            A = place(R)
            if not A or not all(A):
                continue
            cost = fees(patch({i: A, j: out(j, t)}))
            if cost is None:
                continue
            valid[cost] += 1
            if cost <= K:
                groups[i].setdefault(R, {})[t] = cost
    stats = Counter()
    example = {}

    def check(i, j, A, D, extra, t, u, n):
        if not n:
            return
        if t == u:
            extra[roots[t]] = out(roots[t], t)
        q = fees(patch(extra))
        tag = ("blocked" if q is None else "bill" if q > K else "fits") + (
            "Task" if t == u else "Same" if i == j else "Separate"
        )
        stats[tag] += n
        if tag in example:
            return
        details = []
        for r, v, k in ((i, t, A[t]), (j, u, D[u])):
            P = [set(x) for x in rows]
            P[roots[v]].remove(v)
            P[r].add(v)
            assert fees(tuple(B.allowed(M) for M in P)) == k
            details.append([r, v, k])
        M = [set(R) for R in rows]
        if t == u:
            M[roots[t]].remove(t)
        M[i].add(t)
        M[j].add(u)
        Z = tuple(B.allowed(Y) for Y in M)
        assert Z == patch(extra)
        example[tag] = [details, q, Z]

    visible = [{} for _ in range(16)]
    for i, g in enumerate(groups):
        for x, V in g.items():
            visible[i].setdefault(place(x), {}).update(V)
        for x, y in combinations_with_replacement(g, 2):
            A, D = g[x], g[y]
            n = len(A) * (len(A) - 1) // 2 if x == y else len(A) * len(D)
            if n:
                t = next(iter(A))
                u = next(u for u in D if t != u)
                check(i, i, A, D, {i: place(join(x, y))}, t, u, n)
    for i, j in combinations(range(16), 2):
        for x, A in visible[i].items():
            for y, D in visible[j].items():
                shared = A.keys() & D.keys()
                n = len(A) * len(D) - len(shared)
                if n:
                    t, u = next((t, u) for t in A for u in D if t != u)
                    check(i, j, A, D, {i: x, j: y}, t, u, n)
                for t in sorted(shared):
                    check(i, j, A, D, {i: x, j: y}, t, t, 1)
    count = sum(v for c, v in valid.items() if c <= K)
    assert sum(stats.values()) == count * (count - 1) // 2
    allrows = [
        set(rows[i]).union(*(set(G) for G in V.values())) for i, V in enumerate(groups)
    ]
    universal = tuple(B.allowed(x) for x in allrows)
    return {
        "bound": K,
        "family": [count, fees(universal), universal],
        "valid": sorted(valid.items()),
        "sizes": list(map(len, groups)),
        "hist": sorted(stats.items()),
        "witness": example,
    }


def run():
    B = Board()
    data = read("issued_seat", 62)
    warning = issued_warning.run()
    assert warning == read("issued_warning", 63)
    return {
        "seats": [trial(B, data[key], k) for key, k in [("old", 6), ("new", 1)]],
        "warning": warning,
    }


if __name__ == "__main__":
    emit(run)
