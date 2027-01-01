"""All surviving physical purchases at the seven-column floor, with arbitrary travel."""

from collections import deque
from functools import lru_cache
from itertools import combinations, pairwise, permutations, product

import numpy as np

from ..sixtyfour import horizons_travel as T
from ._write import emit


def run():
    data = T.P.panels(7, False)
    pop = list(permutations(range(6)))
    ix = {w: i for i, w in enumerate(pop)}
    pairs = []
    for a, b in T.T.PAIRS:
        for i, w in enumerate(pop):
            if w[a] > w[b]:
                continue
            u = list(w)
            u[a], u[b] = u[b], u[a]
            pairs.append((i, ix[tuple(u)]))
    a, b = np.array(pairs).T
    allbits = (1 << len(pairs)) - 1

    @lru_cache(None)
    def law(V):
        p = []
        m = 0
        for s in V:
            if s == 63:
                m |= 16
                continue
            p += [i for i in range(6) if s >> i & 1 and i not in p]
            m |= 1 << (len(p) - 1)
        p += [i for i in range(6) if i not in p]
        order = [ix[tuple(w[i] for i in p)] for w in pop]
        return data[0, m][order]

    @lru_cache(None)
    def score(V):
        if not V:
            return 0, 0, 0
        z = law(V)
        x = int.from_bytes(np.packbits(z[a] != z[b], bitorder="little"), "little")
        y = u = x
        for j in range(len(V)):
            s, t, _ = score(V[:j] + V[j + 1 :])
            y &= s
            u &= t
        return x, y, u

    N = [[ix[(*w[:j], w[j + 1], w[j], *w[j + 2 :])] for j in range(5)] for w in pop]
    cuts = [{sum(1 << j for j in w[:n]) for n in range(1, 5)} | {63} for w in pop]

    @lru_cache(None)
    def distance(groups):
        ready = [
            sum(1 << i for i, G in enumerate(groups) if z.issuperset(G)) for z in cuts
        ]
        paths = {}
        D = deque()
        for i, k in enumerate(ready):
            if k:
                paths[i, k] = (i, ())
                D.append((i, k))
        while D:
            i, k = D.popleft()
            if k == (1 << len(groups)) - 1:
                return paths[i, k]
            start, moves = paths[i, k]
            for j, h in enumerate(N[i]):
                key = (h, k | ready[h])
                if key not in paths:
                    paths[key] = (start, moves + (j,))
                    D.append(key)
        raise AssertionError(groups)

    board = T.T.old(65, "horizons_travel")
    out = []
    for Q, t in board["rows"]:
        if not t[-1][2]:
            continue
        row = []
        for cap in [4]:
            possible = [[] for _ in Q]
            for k in range(1, cap + 1):
                for slots in combinations(range(7), k):
                    for vals in product(*[(Q[j], 63 - Q[j]) for j in slots]):
                        V = tuple(sorted(vals))
                        if (
                            not V[0]
                            or any(x.bit_count() == 5 for x in V)
                            or any(x & ~y or x == y for x, y in pairwise(V))
                        ):
                            continue
                        hit = sum(1 << i for i in slots)
                        possible[slots[0]].append((hit, V, score(V)))
            seen = [0, 0]
            survivors = []

            def visit(
                left, x, y, z, chosen, seen=seen, possible=possible, survivors=survivors
            ):
                seen[0] += 1
                if not left:
                    seen[1] += 1
                    if x | y | z:
                        return
                    G = {}
                    for j, V in enumerate(chosen):
                        for k in range(1 << len(V)):
                            G[j, k] = law(
                                tuple(a for i, a in enumerate(V) if k >> i & 1)
                            )
                    bad = T.P.damage(
                        G, [(j, (1 << len(V)) - 1) for j, V in enumerate(chosen)]
                    )
                    survivors.append(
                        [
                            chosen,
                            len(bad),
                            bad[:1],
                            None if bad else distance(tuple(chosen)),
                        ]
                    )
                    return
                if left.bit_count() < (3 if x else 2 if y else 1):
                    return
                for hit, V, (l, m, h) in possible[(left & -left).bit_length() - 1]:
                    if hit & ~left:
                        continue
                    r = visit(
                        left ^ hit,
                        x & ~l,
                        (y & ~l) | (x & l & ~m),
                        (z & ~l) | (y & l & ~m) | (x & m & ~h),
                        chosen + [V],
                    )
                    if r:
                        return r

            visit(127, allbits, 0, 0, [])
            row.append([cap, seen, survivors])
            print(
                Q,
                len(survivors),
                len([i for i in survivors if i[3] is not None]),
                flush=True,
            )

        out.append([Q, row])
    return {"plates": out, "orders": len(pop)}


if __name__ == "__main__":
    emit(run)
