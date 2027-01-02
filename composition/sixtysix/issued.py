"""Common late answers and early notice for six length-388 installations."""

from collections import Counter
from itertools import combinations

from ..sixtyfive.issued_notice import complete, xors
from ..sixtyfive.issued_physical import (
    additional,
    environment,
    inspect,
    lift,
    near,
    physical,
    read,
    signature,
)
from ._write import emit


def run():
    G, D, z, _, bank, far = environment()
    old = read("issued_reach", 63)["prefix"]
    H = inspect(G, D, z)[0] + additional(G)
    desc = [t for t, test in read("issued_repair", 65)["rows"] if not test]
    W = []
    for p, q, r, *codes in desc:
        U = old.copy()
        for i, k in zip([p, q, r], codes, strict=True):
            U[i] = lift(G, H[k // 16384], k % 16384)
        W.append(U)
    R = [[signature(w, D) for w in stock] for stock in W]
    tails = [[] for _ in W]
    data = []
    for i, k in combinations(range(15), 2):
        X = z[i] | z[k]
        Y = [[v & X for v in U] for U in R]
        n = 14 if i in G[k] else 16
        T = {}
        for j, h in enumerate(Y):
            V = near(h, i, k, bank, 24) if n == 14 else far(i, k, h)
            assert V
            tails[j].append([i, k, V])
            q = [signature(w, D) & X for w in V]
            s = sum(1 << l for l, u in enumerate(Y) if complete([*u, *q], n))
            assert s >> j & 1
            T.setdefault(s, j)
        sums = [xors(y) for y in Y]
        cover = next(
            L
            for s in range(1, 7)
            for L in combinations(T, s)
            if all(any(m >> j & 1 for m in L) for j in range(6))
        )
        data.append([i, k, n, sums, sorted(T.items()), cover])
    prices = [physical(G, D, z, U, V, 388) for U, V in zip(W, tails, strict=True)]
    profiles = [tuple(t[3][j] for t in data if t[2] == 16) for j in range(6)]
    swaps = []
    for i in [2, 10, 12]:
        for q in set(range(13)) - {2, 10, 12}:
            for j in range(6):
                Z = R[j].copy()
                Z[i] = signature(old[i], D)
                Z[q] = R[j][i]
                h = next(
                    (
                        [a, b]
                        for a, b, n, *_ in data
                        if n == 16 and not far(a, b, [u & (z[a] | z[b]) for u in Z])
                    ),
                    None,
                )
                swaps.append([i, q, j, h])
    return {
        "desc": desc,
        "W": W,
        "tails": tails,
        "prices": prices,
        "data": data,
        "profiles": len(set(profiles)),
        "counts": sorted(
            Counter((a, len(set(b)), len(c)) for _, _, a, b, _, c in data).items()
        ),
        "swaps": swaps,
    }


if __name__ == "__main__":
    emit(run)
