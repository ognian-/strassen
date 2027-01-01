"""Dyad circuits and the installed stock price before one named withdrawal."""

from functools import cache
from itertools import combinations
from math import prod

from ..sixtythree.rightsets_two import lx
from ._write import emit


def circuits():
    census = lx.read("rightsets_all", 64)
    assert (
        census["missed"] == census["repeat"] == census["projection"] == 0
        and not census["added"]
    )
    known = [lx.decode(v[1:]) for v in lx.read("sevenlabels")["packed"]]
    known += [lx.decode(v[3]) for v in lx.read("rightsets_rank", 58)["flips"]]
    # A full card has three fixed legs. Partition every card into fifteen
    # types, each containing exactly one member of every possible list.
    cards = sorted(set().union(*known))
    hits = {x: sum(1 << i for i, G in enumerate(known) if x in G) for x in cards}
    covered = [0] * 15
    groups = [[] for _ in covered]
    left = set(cards)
    while left:
        _, _, x, Y = min(
            (
                len(Y := [i for i, m in enumerate(covered) if not m & hits[x]]),
                -hits[x].bit_count(),
                x,
                Y,
            )
            for x in left
        )
        c = Y[0]
        groups[c].append(x)
        covered[c] |= hits[x]
        left.remove(x)
    assert covered == [(1 << len(known)) - 1] * 15
    support = {tuple(H): [] for H, _, _ in census["spans"]}
    for W in known:
        A = sorted(lx.outer(y, z) for x, y, z in W if x != 195)
        assert len(A) == 14 and lx.FIX in W
        H = lx.key(lx.span(A))
        support[H].append(A)
    out = []
    triangles = []
    for H, lists in support.items():
        P = sorted(set().union(*lists))
        assert set(P) == {x for x in lx.expand(H)[1:] if lx.one(x)}
        C = [(x, y, x ^ y) for x, y in combinations(P, 2) if x ^ y > y and x ^ y in P]
        K = [sum(1 << P.index(x) for x in t) for t in C]
        assert len(lx.span(K)) == len(C) == len(P) - 14
        assert len({tuple(v) for v in lists}) == len(lists)
        out.append([len(P), len(lists), [[lx.one(v) for v in t] for t in C]])
        triangles += C
    pool = sorted(set().union(*(set(A) for Y in support.values() for A in Y)))
    parent = {v: v for v in pool}
    for C in triangles:
        G = {parent[x] for x in C}
        parent = {v: (min(G) if p in G else p) for v, p in parent.items()}
    J = sorted({*parent.values()})
    components = [sorted(v for v in pool if parent[v] == p) for p in J]
    factors = []
    for P in components:
        axes = []
        for H, L in support.items():
            axes.append(
                sorted({sum(1 << i for i, v in enumerate(P) if v in A) for A in L})
            )
        factors.append(axes)
    for i, Y in enumerate(support.values()):
        assert prod(len(L[i]) for L in factors) == len(Y)

    @cache
    def best(k, obligations):
        optimum = (100, 0, 0)
        for S in range(1 << k):
            if S.bit_count() >= optimum[0]:
                continue
            I = S
            for L in obligations:
                ok = False
                for a in L:
                    if a & ~S == 0:
                        ok = True
                        I &= a
                if not ok:
                    break
            else:
                optimum = min(optimum, (S.bit_count() + I.bit_count(), S, I))
        return optimum

    rows = []
    for U in range(1, 512):
        F = []
        for P, V in zip(components, factors, strict=True):
            L = tuple(sorted({tuple(A) for i, A in enumerate(V) if U >> i & 1}))
            F.append(best(len(P), L))
        rows.append((2 + sum(p[0] for p in F), U, F))
    chosen = min(rows)
    deck = [lx.FIX[1:]] * 2
    for P, (_, S, I) in zip(components, chosen[2], strict=True):
        deck.extend(lx.one(x) for R in (S, I) for i, x in enumerate(P) if R >> i & 1)
    assert len(deck) == chosen[0]
    W = [{(y, z) for x, y, z in w} for w in known]
    choices = []
    for j in range(len(deck)):
        rest = set(deck[:j] + deck[j + 1 :])
        i = next(i for i, A in enumerate(W) if A <= rest)
        choices.append(i)
    return {
        "pools": out,
        "coloring": groups,
        "components": [[lx.one(x) for x in p] for p in components],
        "universal": [
            [*x, sorted({w for U in known for w, y, z in U if (y, z) == x})]
            for x in sorted(set.intersection(*W))
        ],
        "prices": [r[:2] for r in rows],
        "chosen": chosen,
        "deck": deck,
        "placements": choices,
    }


if __name__ == "__main__":
    emit(circuits)
