"""Follow the tight terminal slices backwards on two triangles."""

import itertools
from collections import Counter
from functools import cache

from ._triangle import G, Q, S, box, labels, nonzero, subsets

opts = {j: [q for q in Q if S[q] >> j & 1] for j in range(9)}
good = {
    q
    for q in Q
    if sum(S[q] >> j & 1 for j in range(3)) == 1
    and sum(S[q] >> j & 1 for j in range(3, 6)) == 1
}


def projections(n):
    def rec(d, vl, block):
        need = n - len(vl)
        if sum(d) > 3 * need or sum(d[:3]) > need:
            return
        if not any(d):
            for ex in itertools.combinations_with_replacement(
                [q for q in Q if q not in block], need
            ):
                yield tuple(sorted(vl + ex))
            return
        x = max(range(9), key=d.__getitem__)
        for q in opts[x]:
            if q in block:
                continue
            yield from rec(
                tuple(max(0, v - (S[q] >> i & 1)) for i, v in enumerate(d)),
                vl + (q,),
                block,
            )
            block = block | {q}

    yield from rec((3,) * 9, (), set())


def profile(a):
    return [tuple(i for i, q in enumerate(a) if S[q] >> j & 1) for j in range(9)]


def canonical(a):
    return all(tuple(sorted(t[x] for x in a)) >= tuple(a) for t in G)


@cache
def possible(bits, n):
    if bits == 0:
        return True
    if n == 0 or bits.bit_count() > n * 3:
        return False
    j = (bits & -bits).bit_length() - 1
    return any(possible(bits & ~S[q], n - 1) for q in opts[j])


@cache
def choices(bits, n):
    return sum(1 << q for q in Q if possible(bits & ~S[q], n - 1))


def parents(words):
    groups = {}
    for i, (a, b) in enumerate(words):
        for p in itertools.product(subsets(a, 2), subsets(b, 2)):
            groups[p] = groups.get(p, 0) | (1 << i)

    @cache
    def cover(S):
        if not S:
            return ()
        i = S & -S
        trial = [p for p, u in groups.items() if u & i]
        best = []
        for p in trial:
            if all(groups[p] & ~groups[q] & S for q in best):
                best.append(p)
        return min(((p,) + cover(S & ~groups[p]) for p in best), key=len)

    res = cover((1 << len(words)) - 1)
    cover.cache_clear()
    return res


def search(v, k, n):
    m = profile(v)
    V = [S[q] for q in v]
    order = sorted(range(n), key=lambda j: min(len(r) for r in m if j in r))
    X = [0] * n
    GH = sum(1 << x for x in good)
    full = sum(1 << x for x in Q)
    nodes = hits = 0
    best = n + 1
    proof = None

    def rec(left, k, rem, needed):
        nonlocal nodes, hits, best, proof
        nodes += 1
        if not left:
            # every input covered, need minimality
            a = [box((v[i], X[i])) for i in range(n)]
            ever = twice = 0
            for b in a:
                twice |= ever & b
                ever |= b
            if not all(b & ~twice for b in a):
                return
            hits += 1
            w = tuple(zip(v, X, strict=True))
            p = parents(w)
            if len(p) < best:
                best, proof = len(p), (w, p)
            return
        cap = full.bit_count() + 1
        available = 0
        for i in left:
            a = full
            for j in nonzero(V[i]):
                a &= choices(needed[j], rem[j])
            for h, x in enumerate(v):
                if x == v[i] and X[h]:
                    if h < i:
                        a &= -1 << (X[h] + 1)
                    else:
                        a &= (1 << X[h]) - 1
            if not a:
                return
            if a & ~GH:
                available += 1
            b = a.bit_count()
            if b < cap:
                mask, i0, cap = a, i, b
        if k > available:
            return
        i = i0
        left1 = [p for p in left if p != i]
        rr = list(rem)
        for j in nonzero(V[i]):
            rr[j] -= 1
        if available == k and mask & ~GH:
            mask &= ~GH
        for q in nonzero(mask):
            # Keep the full set of possible choices for the second column.
            X[i] = q
            nn = list(needed)
            for j in nonzero(V[i]):
                nn[j] &= ~S[q]
            rec(left1, k - int(q not in good), rr, nn)
            X[i] = 0

    rec(order, k, [len(r) for r in m], [511] * 9)
    return nodes, hits, best, proof


def run(times, inputs):
    result = []
    for n in (10, 11):
        census = Counter()
        raw = eligible = states = minimal = 0
        low = n + 1
        answer = None
        for v in projections(n):
            raw += 1
            if not canonical(v):
                continue
            groups = profile(v)
            k = sum(x not in good for x in v)
            forced = set.union(*(set(c) for c in groups if len(c) == 3))
            if k > n - len(forced):
                continue
            eligible += 1
            nodes, hits, score, proof = search(v, k, n)
            states += nodes
            minimal += hits
            census[score if hits else 0] += 1
            if score < low:
                low = score
                words, early = proof
                answer = []
                for x, y in words:
                    i, j = next((a, b) for a, b in early if a & x == a and b & y == b)
                    answer.append([[labels(i), labels(j)], [labels(x), labels(y)]])
        assert low == 18 - n
        result.append(
            {
                "leaves": n,
                "parents": low,
                "first_projections": raw,
                "eligible": eligible,
                "visits": states,
                "minimal": minimal,
                "prices": sorted(census.items()),
                "paths": answer,
            }
        )
    return result
