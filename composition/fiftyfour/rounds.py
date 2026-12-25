"""Minimum batches among optimal noisy decision trees."""

from collections import Counter
from functools import cache
from itertools import combinations, product

from ..fiftythree.overlaps import conflicts, edit
from .common import old


def reader(P, E):
    d = len(P)
    distances = [
        tuple(j for j, p in enumerate(P) if (p & e).bit_count() == 1) for e in E
    ]
    mask = [sum(1 << j for j in w) for w in distances]
    assert all(mask)
    V = sorted((sum(v), v) for v in product(range(4), repeat=d) if any(v))
    supply = []
    for n, v in V:
        scores = [sum(v[j] for j in range(d) if i >> j & 1) for i in range(1 << d)]
        supply.append(
            (
                n,
                v,
                tuple(
                    sum(1 << i for i, y in enumerate(scores) if y >= x)
                    for x in (1, 2, 3)
                ),
            )
        )

    @cache
    def fixed(a, b, c):
        if not (a | b | c):
            return 0, ()
        return next(
            (n, v) for n, v, (r, s, t) in supply if not (a & ~r or b & ~s or c & ~t)
        )

    @cache
    def cost(x, y):
        need = [0, 0, 0]
        for e, w in zip(E, mask):
            if (x | y) & e == e:
                need[(x & e).bit_count()] |= 1 << w
        return fixed(*need)

    @cache
    def possible(x, y, v):
        if not any(v):
            return ((x, y),)
        i = next(j for j, n in enumerate(v) if n)
        p = P[i]
        u = (*v[:i], v[i] - 1, *v[i + 1 :])
        L = set()
        for m in (p, ~p):
            a = x & m
            b = (x & ~m) | (y & m)
            if a | b:
                L.update(possible(a, b, u))
        return tuple(sorted(L))

    @cache
    def first(x, y, t, k):
        need, v = cost(x, y)
        if need <= t:
            return v
        if k <= 1 or not t:
            return None
        for n, v in V:
            if n > t - 1:
                break
            if all(first(a, b, t - n, k - 1) is not None for a, b in possible(x, y, v)):
                return v
        return None

    def solve(H, t):
        r = next(k for k in range(1, t + 1) if first(H, 0, t, k) is not None)
        v = first(H, 0, t, r)
        stages = []
        if r == 2:
            for x, y in possible(H, 0, v):
                stages.append([x, y, cost(x, y)[1]])
        return r, v, stages

    return solve


def cube(d):
    from .hitdepth import engine, orbits

    N = 1 << d
    P = [sum(1 << i for i in range(N) if i >> j & 1) for j in range(d)]
    E = [(1 << a) | (1 << b) for a, b in combinations(range(N), 2)]
    solve = reader(P, E)
    check = engine(d)
    cnt = Counter()
    logs = []
    for H, z in orbits(d):
        h, l, t = check(H)
        r, v, S = solve(H, t)
        cnt[l == t, 2 * h + 1 == t, r] += z
        logs.append([H, z, h, l, t, r, v, S if l == t < 2 * h + 1 else []])
    return [d, [[*k, v] for k, v in sorted(cnt.items())], logs]


def run(times, inputs):
    logs = []
    for h, i, w, c, E, banks in old("overlaps")["cases"]:
        assert list(conflicts(h, c)) == E
        for mask, (_, v, fixed), *_ in banks:
            P = [p for j, p in enumerate(edit(i, w)) if mask >> j & 1]
            r, X, S = reader(P, E)(h | 32, v)
            assert (r == 1) == (v == fixed)
            logs.append([h, i, w, c, mask, r, X, S])
    return {"edits": logs, "cube": [cube(d) for d in (3, 4)]}
