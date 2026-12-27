"""Chronological prices of choosing which deployed patches have to be replayed."""

from collections import Counter
from functools import cache

from ..fiftyfour.common import past
from ..fiftyfour.maskreplay import Catalogue, Trial, charts


def instance():
    T = past(54, "maskreplay")
    a = T["axes"]
    d = {x: {z for row in a for z in row if b >> z & 1} for x, _, _, b in T["packets"]}
    c = Counter({tuple(s): v for s, v in T["coefficients"]})
    S, L, G = charts(a, d, c)
    assert len(S) == 72270 and len(G) == 412
    return S, L, G, T


@cache
def subsets(n):
    return [tuple(i for i in range(n) if m >> i & 1) for m in range(1 << n)]


def take(w, s):
    return tuple(w[i] for i in s)


def sharp():
    S, L, G, T = instance()
    floor = {m: min(map(S.get, r)) for m, r in G.items()}
    cuts = {}
    full = {}
    replay = {}

    def update(D, key, j, v, wit):
        r = D.setdefault(key, [0, []])
        if j == 0:
            r[0] += 1
        if j == len(r[1]):
            r[1].append([-1, None])
        if v > r[1][j][0]:
            r[1][j] = [v, wit]

    for mask, family in G.items():
        n = mask.bit_count()
        if n < 2:
            continue
        indexes = subsets(n)
        U = len(indexes) - 1
        for C in range(U):
            q = C.bit_count()
            free = U ^ C
            contexts = {}
            for w in family:
                y = take(w, indexes[C])
                contexts.setdefault(y, []).append(w)
            positions = [i for i in range(1, U) if not i & C]
            for y, cases in contexts.items():
                target = min(map(S.get, cases))
                wins = [w for w in cases if S[w] == target]
                worst = [0] * len(wins)
                lower = 0
                table = []
                for A in positions:
                    h = n - A.bit_count()
                    vals = {}
                    for w in cases:
                        x = take(w, indexes[A])
                        t = S[w] - S[x]
                        if x not in vals or t < vals[x][0]:
                            vals[x] = (t, w)
                    high = max(vals.values())
                    low = min(vals.values())
                    d = [
                        S[x] - floor[L[x]] for w in wins for x in (take(w, indexes[A]),)
                    ]
                    first, last = min(d), max(d)
                    lower = max(lower, first)
                    for i, f in enumerate(d):
                        worst[i] = max(worst[i], f)
                    table.append((A, d))
                    update(cuts, (h, q), 0, first, [y, A, wins[d.index(first)]])
                    update(cuts, (h, q), 1, last, [y, A, wins[d.index(last)]])
                    update(cuts, (h, q), 2, high[0] - low[0], [y, A, low, high])
                    if q == h:
                        update(replay, (h,), 0, high[0] - low[0], [y, A, low, high])
                uniform = min(worst)
                z = lower
                while z < uniform and not safe(table, free, z, len(wins)):
                    z += 1
                for j, v in enumerate((lower, z, uniform, max(worst))):
                    update(
                        full, (n, q), j, v, [y, wins[worst.index(uniform)], len(wins)]
                    )
    return S, T, cuts, full, replay


def safe(table, free, z, k):
    # Minimal surviving sets at a common prefix. A subset dominates for finding
    # a counterexample to the universal preservation requirement.
    bank = {0: [(1 << k) - 1]}
    for A, d in table:
        allowed = sum(1 << i for i, x in enumerate(d) if x <= z)
        out = []
        for i in range(A.bit_length()):
            if A >> i & 1:
                for r in bank[A ^ (1 << i)]:
                    v = allowed & r
                    if not v:
                        return False
                    if not any(w & v == w for w in out):
                        out = [w for w in out if v & w != v] + [v]
        bank[A] = out
    return True


def run(times, inputs):
    S, T, cuts, full, replay = sharp()
    assert max(r[1][0][0] for r in replay.values()) == 44
    assert max(r[1][1][0] for (n, q), r in full.items() if q == 0) == 1
    assert max(r[1][3][0] for (n, q), r in full.items() if q == 0) == 4
    src = Catalogue(times)
    g = Trial(src, ())
    base = T["control"]["base"]
    loc = T["control"]["map"]
    assert g.bill == base

    @cache
    def check(v):
        assert g.evaluate(tuple(loc[j] for j in v), require_same=True) == (
            g.extra,
            base + S[tuple(sorted(v))],
        )

    for r in cuts.values():
        for j, (price, (y, A, *data)) in enumerate(r[1]):
            for x in [data[0]] if j < 2 else [w for t, w in data]:
                k = subsets(len(x))[A]
                p = take(x, k)
                u = p + tuple(a for a in x if a not in p and a not in y) + y
                for z in range(len(u) + 1):
                    check(u[:z])
    return {
        "at_cut": sorted(cuts.items()),
        "all_prefixes": sorted(full.items()),
        "same_replay": sorted(replay.items()),
        "checked": check.cache_info().currsize,
    }
