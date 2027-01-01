"""All physical closed walks through seven, beyond fixed link choices."""

from collections import Counter
from functools import cache
from itertools import combinations

from ..sixty.glue import rank
from ..sixtytwo.issued_hints import priced
from ..sixtytwo.issued_pairs import additional, inspect, lift, read, signature, sphere
from ._write import emit


def short(G, D, i, j, X, half=3):
    Q = {
        v: {w: D[min(v, w), max(v, w)] & X for w in G[v] - {i, j}}
        for v in range(len(G))
        if v not in (i, j)
    }

    @cache
    def visits(v):
        F = {v: {0: (v,)}}
        front = [(v, 0, (v,))]
        for _ in range(half):
            new = []
            for a, x, P in front:
                for b, y in Q[a].items():
                    if x ^ y not in F.setdefault(b, {}):
                        F[b][x ^ y] = (*P, b)
                        new.append((b, x ^ y, (*P, b)))
            front = new
        return F

    T = {}
    for v, row in Q.items():
        for w, h in row.items():
            if h and v < w:
                P, R = visits(v), visits(w)
                for k in sorted(P.keys() & R.keys()):
                    for x, L in P[k].items():
                        for y, M in R[k].items():
                            u = x ^ y ^ h
                            if u and (u not in T or len(T[u]) > len(L) + len(M) - 1):
                                T[u] = L + M[-2::-1]
    assert all(len(W) >= 6 and signature(W, D) & X == u for u, W in T.items())
    return dict(sorted(T.items(), key=lambda z: (len(z[1]), z[0])))


def three(Y, S, budget):
    from ..sixtyone.issued_spare import basis, least
    from ..sixtytwo.issued_pairs import complete, xors

    assert rank(Y) == 12
    T = basis(Y)
    K = basis(t for i, t in enumerate(Y) if rank(Y[:i] + Y[i + 1 :]) == 12)
    goal = least(xors(Y), K)
    index = {}
    for x in S:
        if least(x, T):
            index.setdefault(least(x, K), x)
    for a, x in index.items():
        if 3 * len(S[x]) > budget:
            break
        for b, y in index.items():
            if len(S[x]) + 2 * len(S[y]) > budget:
                break
            z = index.get(a ^ b ^ goal)
            if (
                z
                and sum(len(S[v]) for v in (x, y, z)) <= budget
                and complete([*Y, x, y, z], 14)
            ):
                return [S[x], S[y], S[z]]


def four(Y, S, budget=24):
    from itertools import combinations_with_replacement

    from ..sixtyone.issued_spare import basis
    from ..sixtytwo.issued_pairs import complete

    Z = basis(Y)
    assert len(Z) in (12, 13)
    for a, b, c, d in combinations_with_replacement(
        [x for x in S if len(S[x]) <= budget - 18], 4
    ):
        if sum(len(S[v]) for v in (a, b, c, d)) > budget:
            continue
        if complete([*Y, a, b, c, d], 14):
            return [S[v] for v in (a, b, c, d)]


def physical(options, possible):
    from itertools import pairwise

    from ..sixtytwo.issued_hints import choices, menu

    far, (G, D, z, _, _) = menu(True)
    H = inspect(G, D, z)[0] + additional(G)
    old = read("issued_reach", 63)["prefix"]
    info = read("issued_tail", 64)["data"]

    @cache
    def long(i, k):
        return short(G, D, i, k, z[i] | z[k], 6)

    result = []
    witness = None
    for j in possible:
        a, b, u, v = info[j]["changes"]
        W = old.copy()
        for h, c in ((a, u), (b, v)):
            W[h] = lift(G, H[c // 16384], c % 16384)
        R = [signature(t, D) for t in W]
        near = {(i, k): [x & (z[i] | z[k]) for x in R] for i, k in options}
        costs = []
        failures = []
        tails = []
        for (i, k), Y in sorted(near.items(), key=lambda X: rank(X[1])):
            r = rank(Y)
            Z = options[i, k]
            V = priced(Y, 14, Z, 24)
            tag = "link"
            if not V and r >= 12:
                V = four(Y, Z)
                tag = "four"
            if not V and r >= 12:
                V = priced(Y, 14, choices(G, D, z, i, k, 10), 24)
                tag = "long"
            if not V and r == 12:
                V = three(Y, long(i, k), 24)
                tag = "extended"
            if V:
                costs.append([i, k, r, tag, sum(map(len, V))])
                tails.append([i, k, V])
            else:
                extra = None
                if r == 11:
                    extra = priced(Y, 14, Z, 25)
                elif r == 12:
                    extra = four(Y, Z, 25) or three(Y, long(i, k), 25)
                failures.append([i, k, r, extra])
                if r in (11, 12) and not extra:
                    break
        result.append([j, costs, failures])
        if not failures and witness is None:
            for i, k in combinations(range(15), 2):
                if i not in G[k]:
                    V = far(i, k, [x & (z[i] | z[k]) for x in R])
                    assert V
                    tails.append([i, k, V])
            assert len(tails) == 105
            for i, k, V in tails:
                P = [*W, *V]
                assert len(P) <= 17 and sum(map(len, P)) <= 388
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


def run():
    G, _, _, _, D, _, _, _, z = sphere()
    H = inspect(G, D, z)[0] + additional(G)
    old = read("issued_reach", 63)["prefix"]
    near = [(i, j) for i, j in combinations(range(15), 2) if i in G[j]]
    options = {(i, j): short(G, D, i, j, z[i] | z[j]) for i, j in near}
    out = []
    for row in read("issued_tail", 64)["data"]:
        a, b, u, v = row["changes"]
        W = old.copy()
        for h, c in ((a, u), (b, v)):
            W[h] = lift(G, H[c // 16384], c % 16384)
        R = [signature(t, D) for t in W]
        cases = []
        for i, j in near:
            Y = [x & (z[i] | z[j]) for x in R]
            r = rank(Y)
            if r <= 11:
                V = None if r < 11 else priced(Y, 14, options[i, j], 25)
                cases.append([i, j, r, V])
        out.append(cases)
    live = [j for j, t in enumerate(out) if all(u for i, k, r, u in t)]
    return {
        "completion": physical(options, live),
        "types": [
            [i, j, sorted(Counter(map(len, V.values())).items())]
            for (i, j), V in options.items()
        ],
        "all": out,
        "live": [j for j, t in enumerate(out) if all(u for i, k, r, u in t)],
    }


if __name__ == "__main__":
    emit(run)
