"""One more purchase on the seven-prefix routes, with all marginalizations."""

from functools import lru_cache
from itertools import permutations, product

from . import horizons_travel as T
from ._write import emit

np = T.np


def run():
    data = T.P.panels(7, False)
    pop = list(permutations(range(6)))
    ix = {w: i for i, w in enumerate(pop)}
    pairs = []
    for i, w in enumerate(pop):
        for a, b in T.T.PAIRS:
            if w[a] > w[b]:
                continue
            u = list(w)
            u[a], u[b] = u[b], u[a]
            pairs.append((i, ix[tuple(u)]))
    a, b = np.array(pairs).T
    allbits = (1 << len(a)) - 1

    @lru_cache(None)
    def score(V):
        if not V:
            return 0, 0, 0
        # The six-bit mask is a placeholder for the terminal count.
        p = []
        m = 0
        for s in V:
            if s == 63:
                m |= 16
                continue
            r = [i for i in range(6) if s >> i & 1 and i not in p]
            p += r
            m |= 1 << (len(p) - 1)
        p += [i for i in range(6) if i not in p]
        order = [ix[tuple(w[i] for i in p)] for w in pop]
        z = data[0, m][order]
        x = int.from_bytes(np.packbits(z[a] != z[b], bitorder="little"), "little")
        y = u = x
        for j in range(len(V)):
            s, t, _ = score(V[:j] + V[j + 1 :])
            y &= s
            u &= t
        return x, y, u

    board = T.T.old(64, "horizons_travel")

    def one(w, C, cap):
        M = T.cuts(w)
        opens = {}
        for t, k in product(range(len(w) + 1), range(1, 32)):
            if k.bit_count() > cap:
                continue
            g = tuple(
                sorted((M[t, j] if j < 4 else 63) for j in range(5) if k >> j & 1)
            )
            opens.setdefault(g, (t, k))
        trails = [0, 0]

        def test(Q, used, x, y, z):
            if not Q:
                trails[0] += 1
                if x | y | z:
                    return
                trails[1] += 1
                G = T.T.laws(w, np.array([data[0, i] for i in range(32)]))
                if not T.P.damage(G, used):
                    return used
                return
            if len(Q) < (3 if x else 2 if y else 1):
                return
            for g, v in opens.items():
                if Q[0] not in g:
                    continue
                rest = list(Q)
                for i in g:
                    if i not in rest:
                        break
                    rest.remove(i)
                else:
                    l, m, h = score(g)
                    X = x & ~l
                    Y = (y & ~l) | (x & l & ~m)
                    Z = (z & ~l) | (y & l & ~m) | (x & m & ~h)
                    r = test(rest, used + [v], X, Y, Z)
                    if r:
                        return r

        L = set()
        for q in C:
            if len(q) == 8:
                L.add(tuple(q))
            else:
                assert len(q) == 7
                L.update(tuple(sorted([*q, s])) for s in {*M.values(), 63})
        for q in sorted(L):
            v = test(q, [], allbits, 0, 0)
            if v:
                return [w, v, len(L), trails]
        return [w, None, len(L), trails]

    results = {}
    for cap in (2, 3):
        plans = []
        for w, C in sorted(
            board["feasible"], key=lambda x: (min(map(len, x[1])), x[0])
        ):
            row = one(w, C, cap)
            plans.append(row)
            if row[1]:
                break
        print(cap, len(plans), plans[-1], flush=True)
        results[cap] = plans
    return {"plans": results, "laws": score.cache_info().currsize}


if __name__ == "__main__":
    emit(run)
