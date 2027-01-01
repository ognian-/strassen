"""Pay the next two traversals after the incident rank cuts."""

from functools import cache
from itertools import combinations, pairwise

from ..sixty.glue import rank
from ..sixtytwo.issued_hints import choices, menu, priced
from ..sixtytwo.issued_pairs import additional, inspect, lift, read, signature
from ._write import emit
from .issued_near import four, short, three


def run():
    far, (G, D, z, _, _) = menu(True)
    H = inspect(G, D, z)[0] + additional(G)
    old = read("issued_reach", 63)["prefix"]
    info = read("issued_tail", 64)["data"]
    L = read("issued_near", 64)
    possible = [j for j, t in enumerate(L["all"]) if min(r for i, k, r, u in t) == 11]
    candidates = L["live"] + [j for j in possible if j not in L["live"]]
    near = [(i, k) for i, k in combinations(range(15), 2) if i in G[k]]

    @cache
    def bank(i, k):
        return choices(G, D, z, i, k, 10)

    @cache
    def long(i, k):
        return short(G, D, i, k, z[i] | z[k], 6)

    result = []
    witness = None
    for j in candidates:
        a, b, u, v = info[j]["changes"]
        W = old.copy()
        for h, c in ((a, u), (b, v)):
            W[h] = lift(G, H[c // 16384], c % 16384)
        R = [signature(t, D) for t in W]
        costs = []
        tails = []
        T = {(i, k): [x & (z[i] | z[k]) for x in R] for i, k in near}
        for (i, k), Y in sorted(T.items(), key=lambda X: rank(X[1])):
            r = rank(Y)
            Z = bank(i, k)
            V = priced(Y, 14, Z, 26)
            if not V and r == 12:
                V = four(Y, Z, 24) or three(Y, long(i, k), 26)
            if not V:
                costs.append([i, k, r, None])
                break
            costs.append([i, k, r, sum(map(len, V))])
            tails.append([i, k, V])
        result.append([j, costs])
        if len(tails) == 35 and witness is None:
            for i, k in combinations(range(15), 2):
                if i not in G[k]:
                    V = far(i, k, [x & (z[i] | z[k]) for x in R])
                    assert V
                    tails.append([i, k, V])
            assert len(tails) == 105
            for i, k, V in tails:
                P = [*W, *V]
                assert len(P) <= 17 and sum(map(len, P)) <= 390
                for l in P:
                    assert not set(l) & {i, k} and all(
                        y in G[x] for x, y in pairwise([*l, l[0]])
                    )
                Y = [signature(t, D) & (z[i] | z[k]) for t in P]
                assert all(
                    rank(Y[:h] + Y[h + 1 :]) == (14 if i in G[k] else 16)
                    for h in range(len(P))
                )
            witness = {"row": j, "prefix": W, "tails": sorted(tails)}
    return {"check": result, "witness": witness}


if __name__ == "__main__":
    emit(run)
