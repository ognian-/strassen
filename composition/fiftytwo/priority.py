"""One fixed slot. Lexical comparisons with duplicate physical labels preserved."""

from collections import Counter
from itertools import combinations, permutations

from ..fortyeight.links import links, word


def indices(a):
    while a:
        v = a & -a
        yield v.bit_length() - 1
        a -= v


def analyze(G, perms, slot):
    start = next(v for v in G if word(v) == (26, 0, 19, 20, 24) and v[0] == 1)
    Q = [start]
    for v in Q:
        for u in sorted(G[v]):
            if word(u)[slot] == word(start)[slot] and u not in Q:
                Q.append(u)
    W = sorted({word(v) for v in Q})
    alphabet = set(word(start))
    assert all(set(w) == alphabet for w in W)

    def signature(p):
        return tuple(
            sorted(range(len(W)), key=lambda i: tuple(p.index(x) for x in W[i]))
        )

    families = Counter(map(signature, permutations(alphabet)))
    keys = sorted(families)
    active = [
        p
        for i, p in enumerate(
            sorted({tuple(x for x in p if x in alphabet) for p in perms})
        )
        if not 508 >> i & 1
    ]
    assert len(active) >= len(keys)
    # Minimum adjacent swaps and number of actual assignments at the minimum.
    dp = {0: (0, 1)}
    for p in active:
        costs = Counter(
            (
                1 << keys.index(signature(q)),
                sum(q.index(a) > q.index(b) for a, b in combinations(p, 2)),
            )
            for q in permutations(p)
        )
        new = {}
        for (m, d), mult in costs.items():
            for n, (t, r) in dp.items():
                a, c = new.get(m | n, (10**6, 0))
                if d + t <= a:
                    new[m | n] = (d + t, mult * r + (c if d + t == a else 0))
        dp = new
    base = [sum(1 << j for j, u in enumerate(Q) if u in G[v]) for v in Q]
    assert all(
        (base[i] >> j & 1) == (base[j] >> i & 1)
        for i, j in combinations(range(len(Q)), 2)
    )
    under = []
    for p in keys:
        priority = [(p.index(W.index(word(v))), v[0]) for v in Q]
        under.append(
            [sum(1 << j for j, r in enumerate(priority) if r < s) for s in priority]
        )

    def close(S):
        H = base.copy()
        pending = (1 << len(H)) - 1
        while pending:
            j = (pending & -pending).bit_length() - 1
            pending ^= 1 << j
            for k in S:
                Y = H[j] & under[k][j]
                for x in indices(Y):
                    delta = Y & ~(H[x] | 1 << x)
                    if delta:
                        H[x] |= delta
                        pending |= 1 << x
        return tuple(H)

    hist = Counter()
    records = []
    H0 = close([keys.index(signature(p)) for p in active])
    for m, (c, n) in sorted(dp.items()):
        H = close(list(indices(m)))
        if not c:
            assert H == H0
        count = sum((a ^ b).bit_count() for a, b in zip(H, base)) // 2
        diff = sum((a ^ b).bit_count() for a, b in zip(H, H0)) // 2
        records.append([m, c, n, count, diff])
        hist[H] += 1
    assert len(dp) == (1 << len(keys)) - 1
    need = next(
        D
        for k in range(len(keys) + 1)
        for D in combinations(range(len(keys)), k)
        if len({(m & sum(1 << i for i in D), v) for m, _, _, v, _ in records})
        == len({m & sum(1 << i for i in D) for m in dp})
    )
    return {
        "slot": slot,
        "n": len(Q),
        "words": W,
        "active": len(active),
        "orders": sorted(families.items()),
        "needed": need,
        "distinct": len(hist),
        "records": records,
    }


def run(times, inputs):
    graphs = []
    out = []

    def visit(orig, seed, G, mode):
        if orig is None:
            out.extend(analyze(g, mode, i) for g in graphs[:2] for i in [1, 3])
        elif orig != seed and mode:
            graphs.append(G)

    links.run(times, inputs, visit)
    return out
