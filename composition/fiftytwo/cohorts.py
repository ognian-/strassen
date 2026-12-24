"""Disjoint held topology and the two independent ways to alter a service history."""

from collections import Counter, defaultdict
from itertools import combinations, permutations

from .common import old, past


def owner():
    from ..fifty.continuation import get, packs

    P = [x for x, *_ in past(41, "readers")["plan"]]
    F = [set(g[:-1]) for _, v in packs()["packs"] for _, g in v]
    T = set(get("pins")["best"][3])
    probe = next(iter(T & set(P)))
    fixed = {probe, *sorted(T - set.union(*F))[:15]}
    assert len(fixed) == 16 and 73 in [i for i, G in enumerate(F) if probe in G]

    def trial(G):
        At = defaultdict(set)
        for i, g in enumerate(G):
            for x in g:
                At[x].add(i)
        private = {i for i, g in enumerate(G) if any(len(At[x]) == 1 for x in g)}

        def play(plan, change=None):
            marked = set()
            singles = set()
            work = 0
            key = None
            for j, x in enumerate(plan):
                new = At[x] - marked
                if j + len(new) > 83:
                    return
                R = tuple(sorted(new))
                if change and change[0] == j:
                    assert new == set(change[1])
                    R = change[1]
                if not set(R[:-1]) <= private:
                    return
                if 73 in new:
                    key = (j, R)
                singles.update(R[:-1])
                marked.update(new)
                work += max(0, len(R) - 1)
            return marked, key, work, 73 in singles

        marked, (j, v), bill, paid = play(P)
        assert paid
        options = []
        for r in permutations(v):
            z = play(P, (j, r))
            if z and marked <= z[0] and not z[3]:
                options.append(
                    [
                        sum(r.index(a) > r.index(b) for a, b in combinations(v, 2)),
                        r,
                        z[2],
                    ]
                )
        candidates = sorted(At.keys() - set(P))
        hits = valid = 0
        log = []
        for i, w in enumerate(P):
            needed = {t for t in At[w] if G[t] & set(P) == {w}}
            for x in candidates:
                if not needed <= At[x]:
                    continue
                hits += 1
                z = play(P[:i] + [x] + P[i + 1 :])
                if z and marked <= z[0]:
                    valid += 1
                    if not z[-1]:
                        log.append([z[2], i, x, z[1]])
        return [
            [j, v, bill],
            len(marked),
            len(options),
            min(options, default=None),
            len(P) * len(candidates),
            hits,
            valid,
            len(log),
            min(log, default=None),
        ]

    return [trial(F), trial(F[:73] + [fixed] + F[74:])]


def phylo():
    from ..fortyfive.pins import cover

    bank = past(49, "pins")[-1][-1][-1]
    forest = [[frozenset(t[1]) for t in s["trees"]] for s in past(43, "pins").values()]
    forest += [[frozenset(t[1]) for t in s] for s in past(44, "pins")["trees"]]
    mask = max(forest[0][0], key=int.bit_count)
    leaves = [1 << i for i in range(mask.bit_length()) if mask >> i & 1]

    def profile(T):
        def answer(q):
            if isinstance(q, int):
                return q in T
            a, b, c = q
            return any(a & t and b & t and not c & t for t in T)

        return sum(1 << j for j, q in enumerate(bank) if answer(q))

    def score(F):
        return min((a ^ b).bit_count() for a, b in combinations(map(profile, F), 2))

    def nni(G):
        for i, T in enumerate(G):
            V = set(T) | set(leaves)
            for x in sorted(T):
                y = min(
                    (y for y in T if x != y and x & y == x),
                    key=int.bit_count,
                    default=None,
                )
                if y is None:
                    continue
                kids = sorted(v for v in V if v != x and v & x == v and x ^ v in V)
                assert len(kids) == 2
                for t in kids:
                    z = t | (x ^ y)
                    H = G.copy()
                    H[i] = T - {x} | {z}
                    yield H, (i, x, y, z)

    training = list(forest[:-1])
    counts = Counter()
    for G in forest[:-1]:
        for H, _ in nni(G):
            if len(set(H)) != len(H):
                counts["duplicates"] += 1
                continue
            if score(H) < 3:
                counts["initial"] += 1
            training.append(H)
    # Include all passing edits too, so no regression on the training family.
    for G in training:
        for U, V in combinations(G, 2):
            if len(U ^ V) >= 3:
                continue
            a, b = next(iter(U - V)), next(iter(V - U))
            if a & b and a & ~b and b & ~a:
                q = [v & -v for v in (a & b, a & ~b, b & ~a)]
                if q not in bank:
                    bank.append(q)

    def extend(T):
        return set(T) | {
            -j - 1
            for j, q in enumerate(bank)
            if not isinstance(q, int) and profile(T) >> j & 1
        }

    from functools import cache

    extend = cache(extend)
    tables = [[extend(t) for t in G] for G in training]
    take = cover(tables, 3)
    assert take
    initial = len(bank)
    bank[:] = [bank[-x - 1] if x < 0 else x for x in take[2]]
    assert min(map(score, training)) >= 3
    G = forest[-1]
    hist = Counter()
    first = None
    for H, edit in nni(G):
        if len(set(H)) < len(H):
            counts["held_duplicates"] += 1
            continue
        d = score(H)
        hist[d] += 1
        if d < 3 and first is None:
            first = edit
    swap = Counter()
    first2 = None
    for i, T in enumerate(G):
        for a, b in combinations(leaves, 2):
            H = G.copy()
            H[i] = frozenset(
                (v ^ (a | b) if bool(a & v) != bool(b & v) else v) for v in T
            )
            if H == G or len(set(H)) != len(H):
                counts["swap_excluded"] += 1
                continue
            d = score(H)
            swap[d] += 1
            if d < 3 and first2 is None:
                first2 = [i, a, b]
    return {
        "training": len(training),
        "counts": counts,
        "initial": initial,
        "candidates": take[:2],
        "chosen": bank,
        "held": score(G),
        "nni": hist,
        "leaf_exchange": swap,
        "first": [first, first2],
    }


def run(times, inputs):
    z = owner()
    assert [z[0][0][0], z[1][0][0]] == [t[0] for t in old("cohorts")["owner"]]
    return {"owner": z, "phylo": phylo()}
