from ..thirty.travel import earlier, p
from time import perf_counter
from collections import Counter


def search(size, times):
    from .. import planar_pilot as p
    from ..retention_pilot import distances
    from ..twentyeight.probes import trace

    def mul(left, right):
        a, b, c, d = left
        e, f, g, h = right
        return (a * e + b * g, a * f + b * h, c * e + d * g, c * f + d * h)

    def orbit(word):
        m = (1, 0, 0, 1)
        for letter in word:
            m = mul(m, (34, 21, 21, 13) if letter in "(g" else (97, -231, 21, -50))
        a, b, c, d = m
        assert a * d - b * c == 1
        return m

    def cosh2(left, right):
        a, b, c, d = left
        return sum(x * x for x in mul((d, -b, -c, a), right))

    def splits(tree, start=0):
        if not tree:
            return set(), start + 1
        left, mid = splits(tree[0], start)
        right, end = splits(tree[1], mid)
        return left | right | {(start, end)}, end

    def rounded(x, step):
        return (x + step - 1) // step if step else 0

    witnesses = [orbit(w) for w in ("ggghh", "gghgh")]
    traces = [m[0] + m[3] for m in witnesses]
    assert list(map(abs, traces)) == [183060817, 146001035]
    points = [orbit(p.dyck(t)) for t in p.trees(size)]
    start = perf_counter()
    clades = [splits(t)[0] for t in p.trees(size)]
    intervals = {
        (i, j): 1 << k
        for k, (i, j) in enumerate(
            (i, j) for i in range(size) for j in range(i + 2, size + 2)
        )
    }
    bits = [sum(intervals[h] for h in row) for row in clades]
    assert len(intervals) == size * (size + 1) // 2 and all(
        b.bit_count() == size for b in bits
    )
    times["install"] = perf_counter() - start
    times["evaluate"] = 0
    rows = p.loop_rows(size)
    n = len(rows)
    out = {}
    for name, pairs in p.edges(size).items():
        graph = [[] for _ in rows]
        for i, j in sorted(pairs):
            graph[i].append(j)
            graph[j].append(i)
        bounds = [max(abs(col[i] - col[j]) for i, j in pairs) for col in zip(*rows)]
        L = max(cosh2(points[i], points[j]) for i, j in pairs)
        levels = [2, L]

        def hyper(i, j):
            x = cosh2(points[i], points[j])
            while levels[-1] < x:
                levels.append(L * levels[-1] - levels[-2])
            return next(k for k, t in enumerate(levels) if t >= x)

        start = perf_counter()
        S = max((bits[i] & ~bits[j]).bit_count() for i, j in pairs)
        times["install"] += perf_counter() - start
        goals = 0
        result = Counter()
        for g, target in enumerate(rows):
            if size > 6 and g % 47:
                continue
            exact = distances(graph, g)
            old = [
                max(rounded(abs(a - b), d) for a, b, d in zip(row, target, bounds))
                for row in rows
            ]
            hyp = [hyper(i, g) for i in range(n)]
            goals += 1
            start = perf_counter()
            tree = [rounded((v & ~bits[g]).bit_count(), S) for v in bits]
            combined = list(map(max, old, tree))
            times["evaluate"] += perf_counter() - start
            assert tree == [rounded(len(s - clades[g]), S) for s in clades]
            scores = dict(
                loops=old,
                hyper=hyp,
                loops_hyper=list(map(max, old, hyp)),
                clades=tree,
                loops_clades=combined,
            )
            for h in scores.values():
                assert h[g] == 0 and all(abs(h[i] - h[j]) <= 1 for i, j in pairs)
            for s, cost in exact.items():
                if s == g or (size > 6 and s % 19):
                    continue
                result["tasks"] += 1
                result["hyper_gt_loops"] += hyp[s] > old[s]
                result["clades_gt_loops"] += tree[s] > old[s]
                result["hyper_h" + str(hyp[s])] += 1
                for sign, queue in [(1, "forward"), (-1, "reverse")]:
                    for method, h in scores.items():
                        stamp = perf_counter()
                        length, visits, pred = trace(s, g, graph, h, sign)
                        times[method] = times.get(method, 0) + perf_counter() - stamp
                        assert cost == length
                        if method == "loops":
                            control = pred
                        else:
                            assert pred == control
                        result[queue + "_" + method] += len(visits)
        out[name] = dict(
            edgeChecks=len(pairs),
            maskChecks=goals * n,
            max_changed_clades=S,
            max_twice_cosh_edge=L,
            **result,
        )
    if size == 6:
        assert sum(v["tasks"] for v in out.values()) == 36802
    if size == 6:
        assert sum(v["forward_loops"] for v in out.values()) == 1469015
    return dict(
        traces=traces,
        graphs=out,
        maskBits=n * ((size + 1) * size // 2),
        entries=sum(map(len, clades)),
    )


"""Primary price plus worst replacement after one known loss."""


def run(times, inputs):
    panel = earlier("probes")["joint"]["keyed"]
    graph = [set() for _ in range(132)]
    for edges in p.planar.edges(6).values():
        for i, j in edges:
            graph[i].add(j)
            graph[j].add(i)
    req = panel["minimal"]
    out = []
    from ..thirtytwo.common import prev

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

        def placements():
            yield sites
            for i, x in enumerate(sites):
                stay = sum(1 << j for j in sites if j != x)
                need = [v for v in req if not v & stay]
                for y in range(132):
                    if y not in sites and all(t >> y & 1 for t in need):
                        yield [*sites[:i], y, *sites[i + 1 :]]

        offers = []
        for primary in placements():
            cost = sum(costs[j] for j in primary)
            mask = sum(1 << j for j in primary)
            choices = []
            for x in primary:
                missing = [v for v in req if not v & (mask ^ (1 << x))]
                choices.append(
                    [j for j in range(132) if all(t >> j & 1 for t in missing)]
                )
            quotes = [
                [min(D[i][j] + costs[j] for j in menu) for menu in choices]
                for i in range(132)
            ]

            def price(exclude):
                def pair(i, j):
                    vals = [
                        min(u, v)
                        for k, (u, v) in enumerate(zip(quotes[i], quotes[j]))
                        if k not in exclude
                    ]
                    return cost + max(vals), sum(vals), i, j

                return min(pair(i, j) for i in range(132) for j in range(i))

            offers.append(
                [price(()), primary, cost, price((0,)), price((len(primary) - 1,))]
            )
        out.append(
            [
                tag,
                len(offers),
                offers[0],
                min(offers),
                min(offers, key=lambda v: v[3]),
                min(offers, key=lambda v: v[4]),
            ]
        )
    return dict(
        placement=out,
        small=search(6, times.setdefault("six", {})),
        large=search(7, times.setdefault("seven", {})),
    )
