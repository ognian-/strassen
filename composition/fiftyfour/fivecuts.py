"""A sharp five-word obstruction and a classification for arbitrary binary questions."""

from collections import Counter
from functools import cache
from itertools import combinations

from ..fortyseven.common import get


def price(queries):
    @cache
    def solve(x, u, t):
        if any(not x & k for k in (3, 12, 16)):
            return True
        if not t:
            return False
        return any(
            solve(u | (x & e), u & e, t - 1) and solve(u | (x & ~e), u & ~e, t - 1)
            for e in queries
            if x & e and x & ~e
        )

    return next(t for t in range(6) if solve(31, 31, t))


def run(times, inputs):
    cuts = [1, 2, 4, 8, 5, 6, 9, 10]
    catalog = []
    for mask in range(256):
        Q = [x for j, x in enumerate(cuts) if mask >> j & 1]
        if len({tuple((x >> j) & 1 for x in Q) for j in range(5)}) < 5:
            continue
        t = price(Q)
        assert (t == 5) == (sum(x.bit_count() == 2 for x in Q) < 2)
        catalog.append([mask, t])
    V = {w: m for w, b, m in get("hubreads", inputs)["masks"] if m != 7}
    G = {m: [w for w, q in V.items() if q == m] for m in (3, 5, 6)}
    classes = []
    for k, W in G.items():
        C = Counter()
        L = [M for j, M in G.items() if j != k]
        records = {}
        for w in W:
            A, B = (
                [
                    (x ^ w, y ^ w)
                    for x, y in combinations(M, 2)
                    if not ((x ^ w) & (y ^ w))
                ]
                for M in L
            )
            for x, y in A:
                for s, t in B:
                    h = sum(int(z != 0) for z in (x & s, x & t, y & s, y & t))
                    C[h] += 1
                    if h < 2 and h not in records:
                        T = [x ^ w, y ^ w, s ^ w, t ^ w, w]
                        Q = sorted(
                            {
                                sum(1 << j for j, z in enumerate(T) if (z ^ w) >> i & 1)
                                for i in range(12)
                            }
                            - {0}
                        )
                        assert price(Q) == 5
                        records[h] = [T, Q]
        classes.append([k, sorted(C.items()), sorted(records.items())])
    return {"cuts": cuts, "catalog": catalog, "ties": classes}
