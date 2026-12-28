"""Simultaneous and feedback prices for one-error pilot certificates."""

from collections import Counter
from functools import cache
from itertools import combinations

from ..fiftyfive.repairreads import (
    JOINT,
    histories,
    indices,
    necessary,
    reduced,
    verify,
)
from ..fortyseven.common import past

# LP-guided row generation suggested both certificates. Only exact
# integer checks, including the cap of one use per triple, are needed.
FIXED = (
    296,
    460,
    487,
    665,
    764,
    777,
    813,
    894,
    938,
    1061,
    1137,
    1223,
    1242,
    1325,
    1341,
    1423,
    1425,
)
DUAL = {
    337: 1866,
    523: 1728,
    187: 1904,
    670: 200,
    193: 100,
    1: 1321,
    11526: 385,
    0: 1753,
    54: 645,
    1899: 1966,
    7235: 1121,
    23788: 24,
    12411: 410,
    6342: 169,
    6182: 169,
    1235: 200,
    3749: 1121,
    11548: 138,
    23322: 125,
    23524: 137,
    11534: 435,
    10018: 137,
    1476: 338,
    18349: 25,
    18130: 137,
    1896: 238,
    11506: 138,
    11375: 25,
    748: 100,
    3755: 62,
    11979: 125,
    4310: 100,
    19365: 138,
    25174: 25,
    22622: 38,
    36: 200,
    7: 213,
    10291: 25,
    11135: 137,
}


def blind(demands):
    ordered = sorted(demands)
    dual = []
    score = Counter()
    for i, w in sorted(DUAL.items()):
        q = ordered[i]
        dual.append([w, demands[q], hex(q)])
        for j in indices(q):
            score[j] += w
    lower = sum(w * d for w, d, _ in dual)
    over = [[j, s - 2304] for j, s in sorted(score.items()) if s > 2304]
    paid = lower - sum(v for j, v in over)
    assert 2304 * (len(FIXED) - 1) < paid <= 2304 * len(FIXED)
    verify(FIXED, demands)
    return {"order": FIXED, "rows": dual, "need": lower, "over": over, "lower": paid}


def options(r, tbl):
    return [
        (i, s, int(q == r))
        for i, q in sorted(tbl)
        if (q ^ r).bit_count() <= 1
        for s in sorted(tbl[i, q])
    ]


def adaptive(V, keys, limit):
    keys = list(keys)
    W = [sum(((x >> j) & 1) << z for z, j in enumerate(keys)) for i, x, e in V]
    tests = necessary(W, len(keys))
    A = (1 << len(V)) - 1
    Y = sorted({x[0] for x in V})
    L = [sum(1 << j for j, (a, b, c) in enumerate(V) if a == i) for i in Y]
    H = sum(1 << j for j, (a, b, c) in enumerate(V) if c)
    rows = sorted((i, q) for q, ids in tests.items() for i in ids)

    def weight(a, b, t):
        return sum(t + 1 if s & a else int(bool(s & b)) for s in L)

    @cache
    def search(a, b, t, e):
        labels = [y for y, s in zip(Y, L, strict=True) if s & (a | b)]
        if len(labels) <= 1:
            return labels[0]
        if not t or weight(a, b, t) > 1 << t:
            return
        seen = set()
        for i, q in rows:
            if e >> i & 1:
                continue
            r = q & (a | b)
            if not r or r == a | b or r in seen:
                continue
            seen.update([r, r ^ a ^ b])
            c, d = (a & q, b & q | a & ~q), (a & ~q, b & ~q | a & q)
            rev = weight(*c, t - 1) < weight(*d, t - 1)
            if rev:
                c, d = d, c
            g = e | 1 << i
            x = search(*c, t - 1, g)
            if x is None:
                continue
            y = search(*d, t - 1, g)
            if y is not None:
                return [keys[i], x, y] if rev else [keys[i], y, x]

    v = search(H, A ^ H, limit, 0)
    return v, search.cache_info().currsize


def replay(V, tree):
    lengths = Counter()
    cuts = set()

    def descend(q, a, s, e, used):
        if isinstance(q, int):
            assert q == a
            lengths[len(used)] += 1
            return
        j, x, y = q
        assert j not in used
        cuts.add(j)
        k = (s >> j) & 1
        descend((x, y)[k], a, s, e, used | {j})
        if e:
            descend((y, x)[k], a, s, 0, used | {j})

    for a, s, e in V:
        descend(tree, a, s, e, set())
    return sorted(cuts), sorted(lengths.items())


def feedback(book, T, tbl):
    # Three distinct labels have the whole remaining error budget.
    clean = [i for i in range(5) if (i, 36) in tbl]
    assert len(clean) == 3
    table = []
    restricted = {}
    support = {}
    lengths = Counter()
    checks = 0
    for r, keys in sorted(book.items()):
        V = options(r, tbl)
        q, n = adaptive(V, FIXED, 5)
        checks += n
        if q is None:
            perm = list(dict.fromkeys([*keys, *range(len(T))]))
            y, _ = adaptive(V, perm, 5)
            assert y is not None
            support[r], hist = replay(V, y)
            assert hist[-1][0] <= 5
            table.append([r, y, hist])
            for d in range(6, 18):
                q, n = adaptive(V, FIXED, d)
                checks += n
                if q is not None:
                    restricted[r] = [d, q, replay(V, q)[1]]
                    break
            assert restricted[r][2][-1][0] == d
        else:
            support[r], hist = replay(V, q)
        lengths[hist[-1][0]] += 1

    # Compare changing ambiguous pilot receipts, with one additional
    # setup per new address, independent of the fee for actual reads.
    def changed(catalogue):
        stats = Counter()
        for a, b in combinations(catalogue, 2):
            V = set(catalogue[a])
            W = set(catalogue[b])
            stats[len(V), len(W), len(V & W)] += 1
            stats[len(W), len(V), len(V & W)] += 1
        gap = max(k - min(t, u) for t, u, k in stats)
        assert gap <= 0
        return [
            sum(c for (t, u, k), c in stats.items() if k),
            sum(k * c for (t, u, k), c in stats.items()),
            sum((u - k) * c for (t, u, k), c in stats.items()),
            sum((min(t, u) - k) * c for (t, u, k), c in stats.items()),
        ]

    return {
        "clean": clean,
        "depths": sorted(lengths.items()),
        "programs": table,
        "restricted": restricted,
        "checks": checks,
        "retained": [changed(book), changed(support)],
        "keys": sorted(set().union(*map(set, support.values()))),
    }


def run(times, inputs):
    _tips, T, tbl = reduced()
    src = past(55, "crossedits")
    prior = past(55, "repairreads")
    assert set(tbl) == {(k, q) for k, q, *_ in src["classes"]}
    assert sum(src["size"]) == 184350 == sum(t[2] for t in src["classes"])
    book, fixed, dual, trial = histories(tbl, len(T))
    assert (
        {q: K for q, K in prior["agenda"]} == book
        and prior["dual"] == dual
        and prior["blind"] == trial
    )
    assert len(T) == 1669 and len(fixed) == 26395 and JOINT.bit_count() == 33
    b = blind(fixed)
    f = feedback(book, T, tbl)
    ids = sorted(set(FIXED) | set(f["keys"]))

    def key(j):
        return [v.bit_length() - 1 for v in T[j]]

    return {"batch": b, "online": f, "positions": [[j, key(j)] for j in ids]}
