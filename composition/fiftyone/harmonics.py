"""Require one common first removal before a conditional second removal."""

from ..fortyfive.harmonics import signals


def analyze(g, *_):
    atoms = sorted({x for x, i, j in g})
    Q = sorted({i for x, i, j in g} | {j for x, i, j in g})
    assert len(Q) == 24
    terms = {}
    for i in range(64):
        v = sum(((x >> i) & 1) << j for j, x in enumerate(atoms))
        full = (1 << len(atoms)) - 1
        if v not in (0, full) and full ^ v not in terms:
            terms.setdefault(v, i)
    assert len(terms) == 36
    from functools import cache
    from itertools import combinations

    from ..fortythree.harmonics import coloring
    from .common import past

    @cache
    def score(e):
        return coloring(e)[0]

    def check(a, b, m):
        E = [set(), set()]
        for x, i, j in g:
            E[((x & m).bit_count() ^ (x & a == a) ^ (x & b == b)) & 1].add((i, j))
        return [score(tuple(sorted(e))) for e in E]

    out = {}
    for j, (a, b, r, t, js, _) in enumerate(past(47, "harmonics")):
        orig = [i for i in range(64) if t >> i & 1]
        for pair in combinations(js, 2):
            if pair != (15, 19):
                continue
            for D in combinations(orig, 2):
                m = r | (t ^ sum(1 << k for k in D)) | sum(1 << k for k in pair)
                if max(check(a, b, m)) <= 14:
                    out.setdefault(D, []).append([j, pair, m])
    from .common import cover

    G = [{x for x, w in out.items() if any(q[0] == i for q in w)} for i in range(12)]
    L = sorted(set.union(*G))
    return {
        "unrestricted": cover(G),
        "pairs": sorted(out.items()),
        "first": [
            [
                i,
                sum(any(i in x for x in g) for g in G),
                cover([{x for x in g if i in x} for g in G]),
            ]
            for i in sorted(set(sum(L, ())))
        ],
    }


def run(times, inputs):
    return signals(analyze)
