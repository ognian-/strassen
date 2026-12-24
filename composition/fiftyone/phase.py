"""Two exact entry changes at zero switching fee. Enumerate nondominated path profiles."""

from itertools import combinations, pairwise, product

from ..fortythree.phase import get, observe


def run(times, inputs):
    _, S, loss, _ = get("optics")["phase"][0]
    L = [
        [
            loss[(k + int(j >= 3)) % len(loss)][j % 3][(j // 3) ^ int(j % 3 == 0)]
            for j in range(6)
        ]
        for k in range(len(loss))
    ]
    # Nonnegative losses let -1 denote an absent multiplicity pair.
    assert all(v >= 0 for row in L for v in row)
    T = [
        t
        for i in [0, 3]
        for t in product(range(i, i + 3), repeat=4)
        if all(a != b for a, b in pairwise(t))
    ]
    cuts = (None, 0, 1, 2)

    def split(g, d, q):
        if q is None:
            return [g]
        return [[t for t in g if observe(t, d, q) == z] for z in [0, 1]]

    def prune(V):
        ans = []
        for t in sorted(set(V)):
            if not any(all(a <= b for a, b in zip(s, t)) for s in ans):
                ans.append(t)
        return ans

    def merge(groups):
        return prune(tuple(map(max, zip(*q))) for q in product(*groups))

    out = []
    for mark in combinations(product(range(3), range(6)), 2):
        groups = [[], []]
        for q, r in product(cuts, repeat=2):
            for ends in product(range(3), repeat=1 + (r is not None)):
                options = []
                for g in split(T, 1, q):
                    offers = []
                    for a, u in product(range(3), cuts):
                        G = split(g, 2, u)
                        if not all(G):
                            continue
                        cost = S * (1 + 256 * sum(z is not None for z in [q, r, u]))

                        def branch(h, b, *, ends=ends, r=r, a=a, mark=mark, cost=cost):
                            P = [None] * 16
                            for t in h:
                                c = ends[0 if r is None else int(observe(t, 3, r))]
                                cells = ((a, t[1]), (b, t[2]), (c, t[3]))
                                j = 4 * cells.count(mark[0]) + cells.count(mark[1])
                                v = cost + sum(L[x][y] for x, y in cells)
                                if P[j] is None or P[j] < v:
                                    P[j] = v
                            return tuple(-1 if v is None else v for v in P)

                        offers += merge([[branch(h, b) for b in range(3)] for h in G])
                    options.append(prune(offers))
                groups[int(len(set(ends)) > 1 and r != 2)] += merge(options)
        A, B = map(prune, groups)
        out.append([mark, A, B])
    return [S, out]
