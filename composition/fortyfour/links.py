"""Lower bounds from individual priorities, candidate relaxations and first-order fees."""

from functools import cache
from itertools import combinations

from mpmath import iv as I

from ..fortythree.links import links, routes, word
from .common import get


def relax(G, perms):
    start = next(v for v in G if word(v) == (26, 0, 19, 20, 24) and v[0] == 1)
    Q = [start]
    for v in Q:
        for w in sorted(G[v]):
            if word(w)[1::2] == (0, 20) and w not in Q:
                Q.append(w)
    assert len(Q) == 40
    base = [sum(1 << j for j, u in enumerate(Q) if u in G[v]) for v in Q]
    orders = sorted({tuple(x for x in p if x in word(start)) for p in perms})
    masks = [[0] * 40 for _ in Q]
    for k, p in enumerate(orders):
        ranks = [(tuple(p.index(x) for x in word(v)), v[0]) for v in Q]
        for i in range(40):
            for j in range(40):
                if ranks[i] < ranks[j]:
                    masks[i][j] |= 1 << k
    missing = [(a, b) for a, b in combinations(range(40), 2) if not base[a] >> b & 1]
    # Propagate priority sets that force each edge by themselves.
    allp = (1 << len(orders)) - 1
    force = [[allp if m >> j & 1 else 0 for j in range(40)] for m in base]
    while True:
        count = 0
        for a, b in missing:
            q = force[a][b]
            for j in range(40):
                q |= masks[a][j] & masks[b][j] & force[a][j] & force[b][j]
            count += q != force[a][b]
            force[a][b] = force[b][a] = q
        if not count:
            break

    def close(removed):
        H = base.copy()
        left = missing[:]
        while True:
            new = []
            for a, b in left:
                w = H[a] & H[b]
                while w:
                    j = (w & -w).bit_length() - 1
                    if masks[a][j] & masks[b][j] & ~removed:
                        break
                    w &= w - 1
                if w:
                    H[a] |= 1 << b
                    H[b] |= 1 << a
                else:
                    new.append((a, b))
            if len(new) == len(left):
                return len(new)
            left = new

    candidates = sorted(
        {force[a][b] for a, b in missing}, key=lambda m: (m.bit_count(), m)
    )
    lower = candidates[0].bit_count()
    results = []
    for m in candidates:
        n = close(m)
        if n:
            results.append([m.bit_count(), m, n])
            break
    # All 2^16 priority subsets, packed into Python integers. Bit j
    # represents the retained priority set j. Each implication is monotone.
    size = 1 << len(orders)
    universe = (1 << size) - 1
    flags = [universe // ((1 << (1 << k)) + 1) << (1 << k) for k in range(len(orders))]

    @cache
    def table(mask):
        return (
            0
            if not mask
            else flags[(mask & -mask).bit_length() - 1] | table(mask & (mask - 1))
        )

    edges = [[universe if m >> j & 1 else 0 for j in range(40)] for m in base]
    stages = []
    while True:
        work = 0
        for a, b in missing:
            q = edges[a][b]
            for j in range(40):
                w = masks[a][j] & masks[b][j]
                if w:
                    q |= edges[a][j] & edges[j][b] & table(w)
            work += q != edges[a][b]
            edges[a][b] = edges[b][a] = q
        stages.append(work)
        if not work:
            break
    full = universe
    for a, b in missing:
        full &= edges[a][b]
    bits = full.to_bytes(size // 8, "little")
    k = max(i.bit_count() for i in range(size) if not bits[i // 8] >> (i % 8) & 1)
    finalists = [
        allp ^ i
        for i in range(size)
        if i.bit_count() == k and not bits[i // 8] >> (i % 8) & 1
    ]
    checks = [[m, close(m)] for m in finalists]
    assert all(n > 0 for _, n in checks) and not close(0)
    # A signed 2 by 2 rectangle exchanges two letters. The marker is
    # a letter here. Equal words in different modes have zero matrix cost.
    from collections import Counter

    def swaps(a, b):
        mapping = dict(zip(word(Q[a]), word(Q[b])))
        cycles = 0
        while mapping:
            x = next(iter(mapping))
            while x in mapping:
                x = mapping.pop(x)
            cycles += 1
        return len(word(start)) - cycles

    histogram = [
        sorted(
            Counter(
                swaps(a, b) for a, b in missing if edges[a][b] >> (allp ^ m) & 1
            ).items()
        )
        for m in finalists
    ]
    thresholds = []
    for limit in range(5):
        fail = full
        for a, b in missing:
            if swaps(a, b) > limit:
                fail |= edges[a][b]
        if fail == universe:
            thresholds.append(None)
        else:
            arr = fail.to_bytes(size // 8, "little")
            best = max(
                (i.bit_count(), i)
                for i in range(size)
                if not arr[i // 8] >> (i % 8) & 1
            )
            thresholds.append([len(orders) - best[0], allp ^ best[1]])
    return [
        orders,
        len(missing),
        lower,
        results,
        len(orders) - k,
        checks,
        stages,
        histogram,
        thresholds,
    ]


def run(times, inputs):
    data = []
    graphs = []
    ext = get("diameter")["extensions"]

    def collect(orig, seed, G, mode):
        if orig is None:
            data.append([relax(g, mode) for g in graphs[:2]])
        elif orig != seed:
            if mode:
                graphs.append(G)
            # Reverse the endpoints. Every resident component beyond the first
            # can now make the first purchase.
            r = routes(orig, orig - seed, G, ext)
            data.append([mode, r])

    old = I.dps
    try:
        I.dps = 48
        links.run(times, inputs, collect)
    finally:
        I.dps = old
    return data
