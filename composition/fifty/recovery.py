"""One corrupted answer, full feedback and restricted local probes."""

from functools import cache
from itertools import combinations

from ..fortyeight.recovery import compatibility, r


def tree(small, probes, d, depth):
    tables = compatibility(small)

    @cache
    def dfs(clean, used, n):
        if all(table[clean | used] for table in tables):
            return ()
        if not n:
            return None
        for p in range(1, 32) if depth - n < d else probes:
            out = []
            for m in (63 ^ p, p, 0):
                z = dfs(clean & m, (used & m) | (clean & ~m), n - 1)
                if z is None:
                    break
                out.append(z)
            else:
                return (p, out)

    return dfs(32 | small, 0, depth)


def run(times, inputs):
    rows = []
    for h in [26, 27, 30, 31]:
        for P in [*combinations(r.BITS, 2), r.BITS]:
            for d in (0, 1, 2, 3, 4, 5):
                z = tree(h, P, d, 5)
                if z is None:
                    continue

                def leaves(t):
                    return 1 if not t else sum(leaves(u) for u in t[1])

                rows.append([h, P, d, leaves(z), z])
                break
            else:
                rows.append([h, P, None])
    return rows
