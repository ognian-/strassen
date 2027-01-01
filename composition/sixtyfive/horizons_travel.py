"""An arbitrary-motion lower test by shortening the actual joint laws."""

from collections import Counter
from functools import lru_cache
from itertools import combinations, pairwise, permutations, product

import numpy as np

from ..sixtyfour import horizons_travel as T
from ._write import emit


def classes():
    # Build normalized distance-three words. Extend by sorting within identical columns.
    trans = {}
    seen = {n: set() for n in range(1, 7)}
    for n in range(1, 7):

        def images(perm, n=n):
            return [
                min(y, (1 << n) - 1 - y)
                for y in [
                    sum(1 << j for j in range(n) if w >> perm[j] & 1)
                    for w in range(1 << n)
                ]
            ]

        trans[n] = [images(perm) for perm in permutations(range(n))]
    counts = Counter()

    def step(rows, cells):
        n = len(rows)
        counts[n] += 1
        cols = [sum(1 << i for i, w in enumerate(rows) if w >> j & 1) for j in range(7)]
        key = min(tuple(sorted(f[x] for x in cols)) for f in trans[n])
        if key in seen[n]:
            return
        seen[n].add(key)
        if n == 6:
            return
        for ns in product(*(range(1 + (b - a)) for a, b in cells)):
            x = sum(((1 << n) - 1) << a for (a, b), n in zip(cells, ns, strict=True))
            if all((x ^ v).bit_count() >= 3 for v in rows):
                nxt = [
                    q
                    for (a, b), n in zip(cells, ns, strict=True)
                    for q in ((a, a + n), (a + n, b))
                    if q[0] < q[1]
                ]
                step(rows + [x], nxt)

    step([0], [(0, 7)])
    return sorted(seen[6]), [[n, k, len(seen[n])] for n, k in sorted(counts.items())]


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
    def score(V):
        if not V:
            return 0, 0, 0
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
        z = data[0, m][order]
        x = int.from_bytes(np.packbits(z[a] != z[b], bitorder="little"), "little")
        y = u = x
        for j in range(len(V)):
            s, t, _ = score(V[:j] + V[j + 1 :])
            y &= s
            u &= t
        return x, y, u

    sets, counts = classes()
    print(len(sets), counts, flush=True)
    evidence = []
    for Q in sets:
        row = []
        for cap in [2, 3, 4]:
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

            def visit(left, x, y, z, chosen, seen=seen, possible=possible):
                seen[0] += 1
                if not left:
                    seen[1] += 1
                    return chosen if not (x | y | z) else None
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

            z = visit(127, allbits, 0, 0, [])
            row.append([cap, seen, z])
        evidence.append([Q, row])
    print(
        "survivors",
        [sum(bool(row[j][2]) for Q, row in evidence) for j in range(3)],
        flush=True,
    )
    old = T.T.old(64, "horizons_travel")
    checks = []
    for marked, arms in old["arms"].items():
        if marked == "False":
            continue
        X = T.P.panels(7, "blind")
        x = np.array([X[0, i] for i in range(32)])
        for k, r in arms.items():
            n, w, q = r[0]
            assert n == 7 and not T.P.damage(T.T.laws(w, x), list(map(tuple, q)))
            checks.append([marked, k, n, w, q])
    return {
        "levels": counts,
        "rows": evidence,
        "scores": score.cache_info().currsize,
        "marked": checks,
    }


if __name__ == "__main__":
    emit(run)
