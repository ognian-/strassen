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

    extra = [events(s, 27, 81, z[1]) for s, z in zip((-1, 1), data)]

    def digit(g, i, d):
        return sorted(
            {
                (
                    (
                        x % 3 + 3 * int(x // (3 * d) % 3 == i),
                        y % 9 + 9 * int(y // (9 * d) % 3 == i),
                        a,
                        b,
                    ),
                    1,
                )
                for (x, y, a, b), _ in g
            }
        )

    options = sorted(
        {(j, t) for g in E for (x, y, a, b), _ in g for j, t in enumerate((a, b))}
    )
    log = []
    from math import comb

    for i in (-1, 0, 1, 2):
        G = [digit(g, i, 1) for g in E]
        assert G == [digit(g, i, 1) for g in extra]
        H = [digit(g, i, 3) for g in extra]

        def ok(G, q):
            return all(test(G, *[[t for j, t in q if j == h] for h in (0, 1)]))

        for n in range(5):
            best = [q for q in combinations(options, n) if ok(G, q)]
            if best:
                break
        if not best:
            log.append([i, False, ok(H, options)])
            continue
        fresh = [q for q in best if ok(H, q)]
        log.append(
            [
                i,
                n,
                len(best),
                2 + 3 + (comb(len(options), n) - 1).bit_length(),
                best[0],
                len(fresh),
                fresh[:1],
            ]
        )
    return [options, log]
