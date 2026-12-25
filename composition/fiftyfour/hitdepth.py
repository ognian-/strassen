"""Two-hit certificates, repeated clean protocols and small identification tests."""

from collections import Counter
from functools import cache
from itertools import permutations, product

from ..fiftythree.overlaps import conflicts, edit
from .common import old


def plain(P, E):
    @cache
    def cost(H):
        if all(H & e != e for e in E):
            return 0
        return 1 + min(max(cost(H & p), cost(H & ~p)) for p in P if H & p and H & ~p)

    return cost


def orbits(d):
    n = 1 << d
    pool = set(range(1, 1 << n))
    maps = [
        [1 << (sum(((x >> j) & 1) << i for i, j in enumerate(I)) ^ t) for x in range(n)]
        for I in permutations(range(d))
        for t in range(n)
    ]
    for h in range(1, 1 << n):
        if h not in pool:
            continue
        L = [i for i in range(n) if h >> i & 1]
        Q = {sum(g[i] for i in L) for g in maps}
        pool.difference_update(Q)
        if len(L) > 1:
            yield h, len(Q)


def engine(d):
    n = 1 << d
    P = [sum(1 << i for i in range(n) if i >> j & 1) for j in range(d)]
    C = sorted(
        (
            sum(v),
            sum(
                1 << i
                for i in range(1, n)
                if sum(v[j] for j in range(d) if i >> j & 1) >= 2
            ),
        )
        for v in product(range(3), repeat=d)
    )

    @cache
    def local(H):
        if H.bit_count() < 2:
            return 0
        values = []
        for i in range(n):
            if H >> i & 1:
                mask = sum(1 << (i ^ j) for j in range(n) if j != i and H >> j & 1)
                values.append(next(a for a, s in C if not mask & ~s))
        return 1 + max(values)

    @cache
    def clean(H):
        if H.bit_count() < 2:
            return 0
        return 1 + min(max(clean(H & p), clean(H & ~p)) for p in P if H & p and H & ~p)

    @cache
    def ok(x, y, t):
        if (x | y).bit_count() <= 1:
            return True
        if not t or (t + 1) * x.bit_count() + y.bit_count() > 1 << t or local(x) > t:
            return False
        if not x:
            return clean(y) <= t
        if clean(x) >= t:
            return False  # erasure next
        for p in P:
            if all(ok(x & m, (y & m) | (x & ~m), t - 1) for m in (p, ~p)):
                return True
        return False

    def test(H):
        l = local(H)
        h = clean(H)
        v = next(t for t in range(l, 2 * h + 2) if ok(H, 0, t))
        return h, l, v

    return test


def run(times, inputs):
    logs = []
    for d in (3, 4):
        test = engine(d)
        rows = [[H, z, *test(H)] for H, z in orbits(d)]
        data = Counter()
        for H, z, h, l, v in rows:
            assert l <= v <= 2 * h + 1
            data[H.bit_count(), h, l, v] += z
        assert sum(data.values()) == 2 ** (1 << d) - 1 - (1 << d)
        if d == 3:
            assert (
                sum(z for H, z, h, l, v in rows if l < v)
                == len(old("overlaps")["cube"][1])
                == 38
            )
        logs.append([d, rows, [[*k, v] for k, v in sorted(data.items())]])
    case = Counter()
    for h, i, w, c, E, banks in old("overlaps")["cases"]:
        assert list(conflicts(h, c)) == E
        for mask, (m, v, fixed), *_ in banks:
            P = [p for j, p in enumerate(edit(i, w)) if mask >> j & 1]
            clean = plain(P, E)(h | 32)
            case[c, clean, max(m) + 1, v, fixed] += 1
    return {"cube": logs, "edits": [[*k, v] for k, v in sorted(case.items())]}
