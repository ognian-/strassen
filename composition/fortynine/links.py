"""Common-priority edits and single edge fees using the two mask tariffs."""

from itertools import combinations, product

from ..fortyeight.links import I, links, past, relax, routes, word


def edits(G, perms):
    start = next(v for v in G if word(v) == (26, 0, 19, 20, 24) and v[0] == 1)
    perms = sorted({tuple(x for x in p if x in word(start)) for p in perms})
    A, n = relax(G, perms)
    stock = [(k, i) for k in range(n) if not 508 >> k & 1 for i in range(4)]
    results = []
    for h in (1, 2):
        top = [0, (), A]
        for q in combinations(stock, h) if h == 1 else product(stock, repeat=2):
            B, _ = relax(G, perms, list(q))
            diff = len(set(A) ^ set(B))
            if diff > top[0]:
                top = [diff, q, B]
        results.append(top[:2])
        if top[0]:
            break
    B = top[-1]
    p, q = len(A), len(B)
    costs = []
    for cap, setup in product((16, 32, 64, 128, 181, 362), (0, 3, 20)):

        def fee(x):
            y = p + q - x
            return [
                (x + cap - 1) // cap
                + (y + cap - 1) // cap
                + setup * ((x > 0) + (y > 0))
                + abs(p - x),
                x,
                y,
            ]

        costs.append([cap, setup, min(fee(x) for x in range(p + q + 1))])
    return [p, q, results, costs]


def run(times, inputs):
    ext = past(43, "diameter")["extensions"]
    graphs = []
    logs = []

    def visit(orig, seed, G, mode):
        if orig is None:
            logs.extend(edits(g, mode) for g in graphs[:2])
        elif orig != seed:
            if mode:
                graphs.append(G)
            orders = {x[1] for x in orig}
            b = routes(orig, orig - seed, G, ext)[0][2][0][0]
            Q = sorted(seed)
            for x in Q:
                for y in sorted(G[x]):
                    if y[1] in orders and y not in Q:
                        Q.append(y)
            assert {x for x in G if x[1] in orders} == set(Q) | (orig - seed)
            assert all(y[1] != b for x in Q for y in G[x])
            # Before buying b we are in Q. The new edge must leave Q for b.
            options = []
            for x in Q:
                for y in G:
                    if y[1] != b:
                        continue
                    a, c = word(x), word(y)
                    dist = sum(
                        c.index(u) > c.index(v) for u, v in combinations(a, 2)
                    ) + (x[0] != y[0])
                    options.append((dist, x, y))
            result = {}
            for d, x, y in sorted(options):
                if len(result) == 3 and d > max(r[0] for r in result.values()):
                    break
                G[x].add(y)
                G[y].add(x)
                try:
                    for lim, _, bank, prices in routes(orig, seed, G, ext, first=b):
                        if not bank:
                            continue
                        if lim not in result:
                            result[lim] = [d, [None, None], 0]
                        if d != result[lim][0]:
                            continue
                        result[lim][2] += 1
                        for k in (0, 1):
                            v = min(
                                (
                                    [p + q + (p if k else q), x, y, bank[i]]
                                    for p, q, i in prices[0][1]
                                ),
                                default=None,
                            )
                            cur = result[lim][1][k]
                            if cur is None or v < cur:
                                result[lim][1][k] = v
                finally:
                    G[x].remove(y)
                    G[y].remove(x)
            logs.append([mode, len(options), result])

    prev = I.dps
    try:
        I.dps = 48
        links.run(times, inputs, visit)
    finally:
        I.dps = prev
    return logs
