"""Minimum adjacent transpositions across fixed priority slots, by induced order."""

from itertools import combinations, permutations

from ..fortyeight.links import links, relax, word


def analyze(G, perms):
    start = next(v for v in G if word(v) == (26, 0, 19, 20, 24) and v[0] == 1)
    alphabet = set(word(start))
    orders = sorted({tuple(x for x in p if x in alphabet) for p in perms})
    active = [p for j, p in enumerate(orders) if not 508 >> j & 1]
    variable = alphabet - {0, 20}
    classes = sorted(permutations(variable))

    def code(p):
        return 1 << classes.index(tuple(x for x in p if x in variable))

    # For every comparison of two words, the first unequal position is variable.
    Q = [start]
    for v in Q:
        for w in G[v]:
            if word(w)[1::2] == (0, 20) and w not in Q:
                Q.append(w)
    assert len(Q) == 40 and all(set(word(w)[::2]) == variable for w in Q)
    mult = {0: 1}
    dp = {0: (0, ())}
    for p in active:
        nxt = {}
        counts = {}
        for q in permutations(p):
            d = sum(q.index(a) > q.index(b) for a, b in combinations(p, 2))
            for m, (v, L) in dp.items():
                k = m | code(q)
                row = (v + d, L + (q,))
                if k not in nxt or row[0] < nxt[k][0]:
                    counts[k] = mult[m]
                elif row[0] == nxt[k][0]:
                    counts[k] += mult[m]
                if k not in nxt or row < nxt[k]:
                    nxt[k] = row
        dp = nxt
        mult = counts
    base, n = relax(G, orders, physical=True)
    assert n == len(orders)
    assert len(set(base)) == len(base) == 181
    results = []
    best = None
    records = []
    for m, (cost, L) in sorted(dp.items()):
        edits = []
        it = iter(L)
        for j, p in enumerate(orders):
            if 508 >> j & 1:
                continue
            u = list(p)
            for i, v in enumerate(next(it)):
                k = u.index(v)
                while k > i:
                    edits.append((j, k - 1))
                    u[k], u[k - 1] = u[k - 1], u[k]
                    k -= 1
        assert cost == len(edits)
        changed, _ = relax(G, orders, edits, physical=True)
        records.append(changed)
        delta = len(set(base) ^ set(changed))
        results.append([m, cost, delta, len(changed)])
        if delta:
            row = [cost, delta, edits, len(changed)]
            if best is None or row < best:
                best = row

    def needed(features):
        return next(
            D
            for n in range(len(features) + 1)
            for D in combinations(features, n)
            if len({(tuple(bool(m >> i & 1) for i in D), v) for m, _, _, v in results})
            == len({tuple(bool(m >> i & 1) for i in D) for m, _, _, v in results})
        )

    endpoints = sorted({x for L in records for edge in L for x in edge})

    def mark(L, S):
        return len({tuple((word(u), u in S) for u in edge) for edge in L})

    def valid(vals):
        return len(set(zip(vals, map(len, records)))) == len(set(vals))

    for k in range(4):
        for P in combinations(endpoints, k):
            vals = [mark(L, set(P)) for L in records]
            if valid(vals):
                return [
                    classes,
                    sorted(mult.items()),
                    needed(range(6)),
                    P,
                    [[r[0], r[-1], v] for r, v in zip(results, vals)],
                ]
    raise AssertionError


def run(times, inputs):
    graphs = []
    out = []

    def visit(orig, seed, G, mode):
        if orig is None:
            out.extend(analyze(g, mode) for g in graphs[:2])
        elif orig != seed and mode:
            graphs.append(G)

    links.run(times, inputs, visit)
    return out
