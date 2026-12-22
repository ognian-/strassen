from ..thirtyfour.search import trees, trace, distances, perf_counter, placements
from .common import get


def run(times, inputs):
    logs = []
    for n, i, j, key in [(6, 76, 90, "small"), (7, 255, 297, "large")]:
        start = perf_counter()
        edges = trees.edges(n)["tl_only"]
        assert (i, j) in edges or (j, i) in edges

        def intervals(t, a=0):
            if not t:
                return set(), a + 1
            L, b = intervals(t[0], a)
            R, c = intervals(t[1], b)
            return L | R | {(a, c)}, c

        t = list(trees.trees(n))
        A, B = [intervals(t[k])[0] for k in (i, j)]
        assert len(A - B) == n - 1
        rows = trees.loop_rows(n)
        assert len(rows) == len(set(rows))
        times[key] = [perf_counter() - start]
        graph = [[] for _ in rows]
        for x, y in sorted(edges):
            graph[x].append(y)
            graph[y].append(x)
        bounds = [max(abs(c[x] - c[y]) for x, y in edges) for c in zip(*rows)]
        for batch in range(2):
            start = perf_counter()
            visits = cases = 0
            for g, target in enumerate(rows):
                if n > 6 and g % 47:
                    continue
                h = [
                    max(
                        (abs(x - y) + d - 1) // d if d else 0
                        for x, y, d in zip(r, target, bounds)
                    )
                    for r in rows
                ]
                exact = distances(graph, g)
                assert all(i == g or x for i, x in enumerate(h))
                for s, c in exact.items():
                    if s == g or (n > 6 and s % 19):
                        continue
                    for sign in [1, -1]:
                        q = trace(s, g, graph, h, sign)
                        assert q[0] == c
                        cases += 1
                        visits += len(q[1])
            times[key].append(perf_counter() - start)
        assert cases == get("search")[key]["tl_only"]["trials"]
        logs.append([n, i, j, sorted(A), sorted(B), cases, visits])
    return dict(traces=logs, depots=placements())
