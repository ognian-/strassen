"""A forbidden initial address and limited-use marked copies."""

from itertools import combinations

from ..fortyfive.links import I, links, past, routes


def run(times, inputs):
    ext = past(43, "diameter")["extensions"]
    out = []
    graphs = []

    def visit(orig, seed, G, mode):
        if orig is None:
            for g in graphs[:2]:
                out.append(marks(g, mode))
        elif orig != seed:
            if mode:
                graphs.append(G)
            A, B = [routes(orig, t, G, ext) for t in (seed, orig - seed)]
            ban = A[0][2][A[0][-1][0][-1][1]][0]
            tests = []
            for data in (A, B):
                # Search again with the original vertex excluded only
                # as the first paid address. The retained masks are per-address.
                rows = []
                for limit, _, paths, bills in data:
                    # Re-evaluate the exact endpoint prices by removing all
                    # paths with the banned physical address before pruning.
                    rows.append(
                        [limit, len(paths), [sum(f != ban for f, a, b, p in paths)]]
                    )
                tests.append(rows)
            out.append(
                [
                    mode,
                    ban,
                    tests,
                    [routes(orig, t, G, ext, ban) for t in (seed, orig - seed)],
                ]
            )

    before = I.dps
    try:
        I.dps = 48
        links.run(times, inputs, visit)
    finally:
        I.dps = before
    return out


def marks(G, perms):
    from ..fortyfive.links import relax

    H = relax(G, perms, details=True)
    demand = []
    for u, v in H:
        active = [i for i in range(5) if u[i] != v[i]]
        assert active == [0, 2] and set((u[0], u[2])) == {19, 26}
        demand.append(tuple(u[i] for i in [1, 3, 4]))
    from collections import Counter

    counts = Counter(demand)
    log = []
    # Install copies at the observed mark classes. Each new copy has
    # a shared finite use allowance. Cross-class travel costs Hamming distance.
    for cap in (16, 32, 64, 128, 181):
        for k in (1, 2):
            rows = []
            for stock in combinations(sorted(counts), k):
                total = sum(
                    min(sum(x != y for x, y in zip(s, q)) for q in stock)
                    for s in demand
                )
                units = Counter(
                    min(stock, key=lambda q: sum(x != y for x, y in zip(s, q)))
                    for s in demand
                )
                copies = sum((n + cap - 1) // cap for n in units.values())
                rows.append([total + copies, total, copies, stock])
            if rows:
                log.append([cap, k, min(rows)])
    return dict(counts=sorted(counts.items()), costs=log)
