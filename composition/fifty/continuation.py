"""Move the first shared query through its competing owners."""

from itertools import combinations

from ..fortyfive.pins import packs
from ..fortyseven.common import get, past


def replay(delta):

    B = [[set(t[1]) for t in s] for s in past(44, "pins")["trees"]]
    F = [set(g[:-1]) for _, v in packs()["packs"] for _, g in v]
    plan = past(41, "readers")["plan"]
    j0 = next(i for i, (x, *_) in enumerate(plan) if sum(x in g for g in F) > 1)
    if 0 <= j0 + delta < len(plan):
        plan.insert(j0 + delta, plan.pop(j0))
    else:
        return [delta, j0, None]
    T = set(get("pins")["best"][3])
    first = T
    P = {x for x, *_ in plan}

    def trace(G):
        seen = set()
        work = 0
        log = []
        single = set()
        from collections import Counter

        cnt = Counter(x for g in G for x in g)
        for j, (x, *_) in enumerate(plan):
            new = sorted({i for i, g in enumerate(G) if x in g} - seen)
            if j + len(new) > 83:
                return
            for i in new[:-1]:
                if not any(cnt[v] == 1 for v in G[i]):
                    return
                single.add(i)
            work += max(0, len(new) - 1)
            seen.update(new)
            if 73 in new:
                log.append([j, new])
        return seen, work, log, sorted(single)

    if not trace(F):
        return [delta, None]
    seen = trace(F)[0]

    # For existence, private nonplan fillers dominate shared ones. There
    # are enough outside *both* banks, even for the most overlapping pair.
    base = set.union(*F) | P

    def variants(T, i, j):
        lo, hi = next((x, y) for x, y in ((0, 83), (83, 163), (163, 224)) if x <= i < y)
        allowed = (T & P) - set.union(
            *(F[owner] for owner in range(lo, hi) if owner not in (i, j))
        )
        for k in range(len(allowed) + 1):
            for subset in combinations(sorted(allowed), k):
                if not subset and i in seen:
                    continue
                yield set(subset)

    count = 0
    best = None
    owners = set()
    for tag, fam in enumerate(B):
        if first in fam:
            continue
        for idx, U in enumerate(fam):
            for j in range(len(F)):
                if j == 73:
                    continue
                for a in variants(first, 73, j):
                    for b in variants(U, j, 73):
                        if j < 83 and a & b:
                            continue
                        g = a | set(sorted(first - base)[: 16 - len(a)])
                        h = b | set(sorted(U - base - g)[: 16 - len(b)])
                        assert len(g) == len(h) == 16
                        G = F[:]
                        G[73], G[j] = g, h
                        r = trace(G)
                        if r and seen <= r[0]:
                            count += 1
                            owners.add(tuple(r[-1]))
                            if 73 not in r[-1]:
                                row = [r[1], tag, idx, j, sorted(g), sorted(h), r[-1]]
                                if best is None or row < best:
                                    best = row
    return [delta, j0, count, sorted(owners), best, trace(F)[1:]]


def run(times, inputs):
    from multiprocessing import Pool

    with Pool(3) as p:
        return p.map(replay, range(len(past(41, "readers")["plan"])))
