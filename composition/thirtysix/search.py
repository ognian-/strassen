from ..thirtyfour.search import placements, trees, trace, distances


def run(times, inputs):
    # A union with all rotation edges inherits the maximal TL clade change.
    out = []
    for n in (6, 7):
        pairs = set().union(*trees.edges(n).values())
        rows = trees.loop_rows(n)
        assert len(rows) == len(set(rows))
        G = [[] for _ in rows]
        for x, y in sorted(pairs):
            G[x].append(y)
            G[y].append(x)
        limits = [max(abs(c[x] - c[y]) for x, y in pairs) for c in zip(*rows)]
        cases = visits = 0
        for g in range(0, len(G), 47 if n > 6 else 3):
            costs = distances(G, g)
            H = [
                max(
                    (abs(x - y) + d - 1) // d if d else 0
                    for x, y, d in zip(r, rows[g], limits)
                )
                for r in rows
            ]
            assert H.count(0) == 1
            for s in range(0, len(G), 19 if n > 6 else 2):
                if s == g:
                    continue
                for sign in [1, -1]:
                    a = trace(s, g, G, H, sign)
                    assert costs[s] == a[0]
                    cases += 1
                    visits += len(a[1])
        out.append([n, len(G), len(pairs), cases, visits])
    return dict(graphs=out, depots=placements(True))
