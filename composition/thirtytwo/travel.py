"""Primary price plus worst replacement after one known loss."""

from ..thirty.travel import earlier, p


def run(times, inputs):
    panel = earlier("probes")["joint"]["keyed"]
    graph = [set() for _ in range(132)]
    for edges in p.planar.edges(6).values():
        for i, j in edges:
            graph[i].add(j)
            graph[j].add(i)
    req = panel["minimal"]
    out = []
    from .common import prev

    D = []
    for depot in range(132):
        dist = [999] * 132
        dist[depot] = 0
        q = [depot]
        for j in q:
            for k in sorted(graph[j]):
                if dist[k] > dist[j] + 1:
                    dist[k] = dist[j] + 1
                    q.append(k)
        D.append(dist)
    for tag, P, best, (depot, sites, _), _ in prev("travel"):
        costs = [1] * 132 if tag == "unit" else p.get("probes", p.XXVI)["costs"]
        mask = sum(1 << i for i in sites)
        opts = {}
        for x in sites:
            available = mask ^ (1 << x)
            need = [v for v in req if not v & available]
            if need:
                opts[x] = [j for j in range(132) if all(t >> j & 1 for t in need)]
        fees = [
            [min((D[i][j] + costs[j], j) for j in choices) for choices in opts.values()]
            for i in range(132)
        ]

        def two(i, j):
            v = [min(a, b) for a, b in zip(fees[i], fees[j])]
            return [max(x for x, k in v), sum(x for x, k in v), i, j, v]

        fixed = min(two(i, i) for i in range(132))
        assert P + fixed[0] == best
        double = min(two(i, j) for i in range(132) for j in range(i))
        assert all(
            D[i][j] + b[0] >= a[0]
            for i in range(132)
            for j in range(132)
            for a, b in zip(fees[i], fees[j])
        )
        out.append([tag, P, list(opts), fixed, double])
    return out
