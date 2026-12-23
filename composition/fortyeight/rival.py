"""Coarsen the two refined residues independently and minimize shared clock cuts."""

from itertools import combinations

from ..fortyseven.rival import events, get, graph


def run(times, inputs):
    data = get("rival")["data"]
    E = [events(s, 9, 27, z[1]) for s, z in zip((-1, 1), data)]

    def test(rows, L, R):
        A, B = [graph(e, 10**40, L, R) for e in rows]
        return [
            [(i, j) for i, j in x if i in h and j in h and h[i] != h[j]]
            for (g, x), (h, y) in ((A, B), (B, A))
        ]

    def minimize(rows):
        opts = sorted(
            {
                (j, t)
                for g in rows
                for (x, y, a, b), _ in g
                for j, t in enumerate((a, b))
            }
        )
        tested = 0
        for n in range(len(opts) + 1):
            for q in combinations(opts, n):
                tested += 1
                w = test(rows, *[[t for j, t in q if j == i] for i in (0, 1)])
                if all(w):
                    return [tested, q, w]

    log = []
    for j in (0, 1):
        for i in range(3):

            def code(x, y, a, b, *, i=i, j=j):
                if not j:
                    return x % 3 + 3 * (x // 3 == i), y, a, b
                return x, y % 9 + 9 * (y // 9 == i), a, b

            rows = [[(code(*k), t) for k, t in g] for g in E]
            w = test(rows, range(25), range(23))
            log.append([j, i, list(map(len, w)), minimize(rows) if all(w) else None])
    return {"cuts": minimize(E), "binary": log}
