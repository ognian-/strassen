"""One early selector for every admissible physical edit, prior to committing the seats."""

from collections import Counter
from functools import cache
from itertools import combinations

from ..sixtythree import issued_warning
from ..sixtythree.issued_wide import MASKS, Board, masks, read
from ._write import emit


def trial(B, entry, K):
    roots = B.first.copy()
    for t, i in entry["changes"]:
        roots[t] = i
    Y = tuple(frozenset(t for t, x in enumerate(roots) if x == i) for i in range(16))
    W = tuple(B.allowed(row) for row in Y)
    F = [tuple(masks(v)) for v in entry["groups"]]
    amounts = [B.index.count(c) for c in range(6)]

    @cache
    def plan(A):
        if any(not t or not all(t) for t in A):
            return 10**6, ()
        costs = []
        for c, m in enumerate(amounts):
            for g in F:
                costs.append(
                    min((m * sum(not A[i][c] & s for i in g), s) for s in (1, 2, 4))
                )
        return sum(t[0] for t in costs), tuple(t[1] for t in costs)

    assert plan(W)[0] == K

    @cache
    def row(J):
        return B.allowed(J)

    def union(L):
        Z = [set() for _ in Y]
        for i, t in L:
            Z[i].add(t)
        A = tuple(row(u | v) for u, v in zip(Y, Z, strict=True))
        return A, plan(A)

    edits = []
    for t in MASKS:
        j = roots[t]
        for i in masks(B.options[t]):
            if i == j:
                continue
            U = list(W)
            U[i] = row(Y[i] | {t})
            U[j] = row(Y[j] - {t})
            if plan(tuple(U))[0] <= K:
                edits.append((i, t))
    assert len(edits) == {6: 2176, 1: 2148}[K]
    U, c = union(edits)
    assert c[0] == K + 1
    old = read("issued_seats", 64)["seats"][int(K == 1)]
    assert old["family"] == [len(edits), c[0], list(map(list, U))]
    witness = old["witness"]["billSame"][0]
    V = {(i, t) for i, t, k in witness}
    assert V <= set(edits) and union(V)[1][0] > K
    (i, t), _other = sorted(V)
    # First bin covers as many tickets as coexist with one of the opposing commitments.
    E = [p for p in edits if union([(i, t), p])[1][0] <= K]
    covered = set(E)
    D = [p for p in edits if p not in covered]
    groups = [E, D]
    out = []
    for M in groups:
        A, (q, S) = union(M)
        assert q <= K
        out.append([len(M), A, q, S])
    return {
        "fee": K,
        "edits": len(edits),
        "forbidden": witness,
        "all": c[0],
        "groups": out,
        "exceptions": D,
        "log": sorted(Counter(s for i, t in D for s in [i]).items()),
    }


def distances(bits):
    # Shortened Hamming encoding with non-check columns among 1,...,n.
    n = bits
    while 2 ** (n - bits) < n + 1:
        n += 1
    free = [j for j in range(1, n + 1) if j & (j - 1)]
    W = []
    for i in range(1 << bits):
        q = w = 0
        for k, r in enumerate(free):
            if i >> k & 1:
                q ^= r
                w |= 1 << (r - 1)
        w |= sum(1 << ((1 << j) - 1) for j in range(n - bits) if q >> j & 1)
        W.append(w)
    assert min((u ^ v).bit_count() for u, v in combinations(W, 2)) >= 3
    return n, W


def run():
    B = Board()
    data = read("issued_seat", 62)
    warning = issued_warning.run()
    assert warning == read("issued_warning", 63)
    return {
        "seats": [trial(B, data[key], k) for key, k in [("old", 6), ("new", 1)]],
        "warning": warning,
        "codes": [distances(b) for b in (1, 2, 3, 4, 6, 7)],
    }


if __name__ == "__main__":
    emit(run)
