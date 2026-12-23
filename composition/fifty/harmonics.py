"""One further parity insertion after each minimal failing triple."""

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
    dp = {0: []}
    for pair, w in out.items():
        z = sum(1 << q[0] for q in w)
        for mask, p in list(dp.items()):
            if (mask | z) not in dp or len(dp[mask | z]) > len(p) + 1:
                dp[mask | z] = p + [pair]
    best = dp[4095]
    return {
        "pairs": len(out),
        "most": max(map(len, out.values())),
        "chosen": [[k, out[k]] for k in best],
    }


def run(times, inputs):
    return signals(analyze)
