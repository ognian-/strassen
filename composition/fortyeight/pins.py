"""Triplet answer classes and two simultaneous first-encounter substitutions."""

from itertools import combinations

from ..fortyfive.pins import cover, packs
from ..fortyseven.common import get, past


def run(times, inputs):
    z = past(43, "pins")
    A = [[set(t[1]) for t in p["trees"]] for p in z.values()]
    B = [[set(t[1]) for t in s] for s in past(44, "pins")["trees"]]
    groups = A + B

    def answer(g, t):
        i, j, k = t
        return any(x & i and x & j and not x & k for x in g)

    # A and B have different leaf sets. Clade tests on absent leaves
    # are false. Choose three present on each offending tree.
    bad = [(u, v) for g in groups for u, v in combinations(g, 2) if len(u ^ v) < 3]
    assert len(bad) == 2
    u, v = bad[0]
    bits = set.union(
        *[{1 << j for j in range(x.bit_length()) if x >> j & 1} for x in u | v]
    )
    classes = {}
    for i, j in combinations(sorted(bits), 2):
        X = [g for H in groups for g in H]
        for k in sorted(bits - {i, j}):
            t = i, j, k
            if not all(answer(x, t) != answer(y, t) for x, y in bad):
                continue
            key = tuple(answer(g, t) for g in X)
            if key in classes:
                classes[key][0] += 1
            else:
                augmented = [
                    [g | ({-1} if answer(g, t) else set()) for g in H] for H in groups
                ]
                classes[key] = [1, t, cover(augmented, 3)]
    proof = list(classes.values())
    F = [set(g[:-1]) for _, v in packs()["packs"] for _, g in v]
    plan = past(41, "readers")["plan"]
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
    return {
        "proof": proof,
        "base": trace(F)[1:],
        "count": count,
        "owners": sorted(owners),
        "first": best,
    }
