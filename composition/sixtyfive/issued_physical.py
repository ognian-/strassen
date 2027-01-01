"""Reopen the incident holes and physically certify the paid installation."""

from collections import Counter
from functools import cache
from itertools import combinations, pairwise

from ..sixty.glue import rank
from ..sixtyfour.issued_near import four, short, three
from ..sixtytwo.issued_hints import choices, menu, priced
from ..sixtytwo.issued_pairs import additional, inspect, lift, read, signature
from ._write import emit


def environment():
    far, (G, D, z, _, _) = menu(True)
    H = inspect(G, D, z)[0] + additional(G)
    old = read("issued_reach", 63)["prefix"]
    info = read("issued_tail", 64)["data"]

    def stock(j, r=None, c=None):
        a, b, u, v = info[j]["changes"]
        W = old.copy()
        for h, x in [(a, u), (b, v)] + ([] if r is None else [(r, c)]):
            W[h] = lift(G, H[x // 16384], x % 16384)
        return W

    @cache
    def bank(i, k, t):
        if t == 10:
            return choices(G, D, z, i, k, 10)
        return short(G, D, i, k, z[i] | z[k], t)

    return G, D, z, stock, bank, far


def physical(G, D, z, W, tails, limit):
    assert len(W) == 13 and all(len(w) == 28 and min(w) >= 15 for w in W)
    assert sorted((i, k) for i, k, V in tails) == list(combinations(range(15), 2))
    bills = []
    for i, k, V in tails:
        P = [*W, *V]
        bills.append(sum(map(len, P)))
        assert len(P) <= 17 and bills[-1] <= limit
        for walk in P:
            assert not set(walk) & {i, k} and all(
                y in G[x] for x, y in pairwise([*walk, walk[0]])
            )
        Y = [signature(t, D) & (z[i] | z[k]) for t in P]
        assert all(
            rank(Y[:h] + Y[h + 1 :]) == (14 if i in G[k] else 16) for h in range(len(P))
        )
    return sorted(Counter(bills).items())


def near(Y, i, k, bank, s):
    r = rank(Y)
    if r < 11:
        return None
    if r == 11:
        return priced(Y, 14, bank(i, k, 3), s)
    V = priced(Y, 14, bank(i, k, 10), s)
    if V:
        return V
    if r == 12:
        return four(Y, bank(i, k, 3), s) or three(Y, bank(i, k, 6), s)
    if r == 13:
        return four(Y, bank(i, k, 3), s)
    return None


def trial(G, D, z, bank, far, stocks, limit=24):
    records = []
    winner = None
    for desc, W in stocks:
        R = [signature(w, D) for w in W]
        nearpairs = {
            (i, k): [x & (z[i] | z[k]) for x in R]
            for i, k in combinations(range(15), 2)
            if i in G[k]
        }
        tails = []
        note = [desc, []]
        for (i, k), Y in sorted(nearpairs.items(), key=lambda g: rank(g[1])):
            r = rank(Y)
            V = near(Y, i, k, bank, limit)
            if not V:
                if limit == 24 and r == 13:
                    note[1] = [i, k, r, "open"]
                    continue
                q = near(Y, i, k, bank, 25) if limit == 24 and r == 12 else None
                note[1] = [i, k, r, "extra" if q else "excluded"]
                if not q:
                    break
            else:
                tails.append([i, k, V])
        records.append(note)
        if not note[1] and winner is None:
            for i, k in combinations(range(15), 2):
                if i not in G[k]:
                    V = far(i, k, [x & (z[i] | z[k]) for x in R])
                    assert V
                    tails.append([i, k, V])
            prices = physical(G, D, z, W, tails, 364 + limit)
            winner = {
                "code": desc,
                "prefix": W,
                "tails": sorted(tails),
                "prices": prices,
            }
    return {"rows": records, "winner": winner}


def run():
    G, D, z, stock, bank, far = environment()
    old = []
    for h, v, k in ((63, "issued_reach", 392), (64, "issued_margin", 390)):
        p = read(v, h)
        if h == 64:
            p = p["witness"]
        old.append(physical(G, D, z, p["prefix"], p["tails"], k))
    data = read("issued_third", 65)["inventory"]
    stocks = [([j, r, c], stock(j, r, c)) for j, r, n, V in data for c in V]
    out = trial(G, D, z, bank, far, stocks)
    return {"old": old, **out}


if __name__ == "__main__":
    emit(run)
