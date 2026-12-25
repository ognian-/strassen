"""Two changed addresses with every original owner still served."""

from collections import Counter, defaultdict
from functools import cache
from itertools import combinations

from ..fifty.continuation import get, packs
from .common import past


def sources():
    P = [x for x, *_ in past(41, "readers")["plan"]]
    F = [set(g[:-1]) for _, v in packs()["packs"] for _, g in v]
    T = set(get("pins")["best"][3])
    probe = next(iter(T & set(P)))
    fixed = {probe, *sorted(T - set.union(*F))[:15]}
    return P, (F, F[:73] + [fixed] + F[74:])


def table(F):
    H = defaultdict(int)
    for i, G in enumerate(F):
        for x in G:
            H[x] |= 1 << i
    assert {1 << i for i in range(len(F))} <= set(H.values())
    return H


def dates(P, H):
    state = 0
    out = []
    for x in P:
        out.append(H[x] & ~state)
        state |= H[x]
    return state, out


def replace(P, F):
    H = table(F)
    prev, blocks = dates(P, H)
    paid = sum(g ^ (1 << (g.bit_length() - 1)) for g in blocks if g)
    private = paid.bit_count()
    old = prev ^ paid
    pay = Counter()
    for g in blocks:
        if g.bit_count() > 1:
            pay[g.bit_count()] += 1
    unused = defaultdict(list)
    for x in sorted(H.keys() - set(P)):
        unused[H[x]].append(x)

    @cache
    def cover(mask):
        return [v for v in unused if not mask & ~v]

    result = [Counter() for _ in range(3)]
    elig = Counter()
    winners = {}
    examples = {}
    rates = Counter()
    priority = Counter()
    witnesses = {}

    def process(i, j, N, z, A, B, u, v, count, tag):
        if not count:
            return
        # A is the new earlier set and B the new later set.
        changes = {}
        for w, R in ((i, A), (j, B & ~A)):
            a = R
            while a:
                b = a & -a
                a ^= b
                hit = z.get(b, 1000)
                if hit <= w:
                    continue
                if hit < 1000:
                    changes[hit] = changes.get(hit, N[hit]) ^ b
                changes[w] = changes.get(w, N[w]) | b
        h = 0
        actual = gain = swaps = 0
        free = False
        drop = 0
        for t, g in enumerate(N):
            r = changes.get(t, g)
            if t + r.bit_count() > 83:
                return
            if r:
                h += 1
                last = 1 << (r.bit_length() - 1)
                actual += bool(last & paid)
                free |= last == 1 << 73
                drop += (r & old & ~last).bit_count()
                if f := r & paid:
                    gain += 1
                    swaps += (r >> f.bit_length()).bit_count()
        work = (prev | A | B).bit_count() - h
        result[tag][work, actual, drop, gain, swaps] += count
        assert actual <= drop
        if actual and not drop:
            rates[tag, actual] += count
        if free:
            priority[tag, actual, work] += count
            record = [-actual, work, i, j, u, v]
            if tag not in witnesses or record < witnesses[tag]:
                witnesses[tag] = record
        for key, metric in (
            ("native", (-actual, drop, work)),
            ("joint", (-gain, swaps, work)),
            ("bill", (work, -actual, drop)),
            ("noLoss", (drop, -actual, work)),
        ):
            key = (tag, key)
            score = (*metric, i, j, u, v)
            if key not in winners or score < winners[key]:
                winners[key] = score
                examples[key] = [i, j, u, v, work, actual, drop, gain, swaps]

    for i, j in combinations(range(len(P)), 2):
        Q = P[:]
        Q[i] = Q[j] = -1
        H[-1] = 0
        after, N = dates(Q, H)
        need = prev & ~after
        z = {}
        for pos, g in enumerate(N):
            while g:
                b = g & -g
                z[b] = pos
                g ^= b
        # Allow either replacement to reuse the other vacated address.
        # Distinguish two unused, one unused and a pure interchange.
        R, S = H[P[j]], H[P[i]]
        for a, L in unused.items():
            for b in cover(need & ~a):
                M = unused[b]
                n = len(L) * (len(M) - int(a == b))
                if n:
                    elig[0] += n
                    process(i, j, N, z, a, b, L[0], M[int(a == b)], n, 0)
        for a in cover(need & ~S):
            L = unused[a]
            elig[1] += len(L)
            process(i, j, N, z, a, S, L[0], P[i], len(L), 1)
        for b in cover(need & ~R):
            L = unused[b]
            elig[1] += len(L)
            process(i, j, N, z, R, b, P[j], L[0], len(L), 1)
        elig[2] += 1
        process(i, j, N, z, R, S, P[j], P[i], 1, 2)
    return {
        "paid": private,
        "blocked": pay,
        "groups": len(unused),
        "unused": sum(map(len, unused.values())),
        "eligible": elig,
        "hist": [sorted(t.items()) for t in result],
        "front": sorted(examples.items()),
        "priority": sorted(priority.items()),
        "examples": witnesses,
        "noLoss": sorted(rates.items()),
    }


def run(times, inputs):
    P, lists = sources()
    return [replace(P, F) for F in lists]
