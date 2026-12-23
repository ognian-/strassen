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
    from itertools import product

    for i, j in product(range(3), repeat=2):
        if i != j:
            continue
        rows = [
            [
                ((x % 3 + 3 * int(x // 3 == i), y % 9 + 9 * int(y // 9 == j), a, b), t)
                for (x, y, a, b), t in g
            ]
            for g in E
        ]
        w = test(rows, range(25), range(23))
        log.append([i, j, list(map(len, w)), minimize(rows) if all(w) else None])
    return log
