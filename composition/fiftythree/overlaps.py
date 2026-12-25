"""A common recovery action under overlapping answers and one corruption."""

from collections import Counter
from functools import cache
from itertools import combinations, product

from ..fiftytwo.protocols import compatibility, panel, r


@cache
def conflicts(h, common):
    T = compatibility(h)

    def ok(s):
        return not s or (
            all(r.bill(s, d)[0][0] <= (60 if s & h else 72) for d in (0, 1))
            if common
            else all(t[s] for t in T)
        )

    H = h | 32
    E = tuple(s for s in range(64) if s & H == s and s.bit_count() == 2 and not ok(s))
    assert all(ok(s) == all(s & e != e for e in E) for s in range(64) if s & H == s)
    return E


def depth(H, P, E):
    diffs = {
        e: tuple(k for k, p in enumerate(P) if (p & e).bit_count() == 1) for e in E
    }
    if not all(diffs.values()):
        return None
    local = [
        max(
            0,
            min(
                sum(v)
                for v in product(range(3), repeat=len(P))
                if all(
                    sum(v[j] for j in w) >= 2 for e, w in diffs.items() if e >> i & 1
                )
            ),
        )
        for i in range(H.bit_length())
        if H >> i & 1
    ]
    fixed = min(
        sum(v)
        for v in product(range(4), repeat=len(P))
        if all(sum(v[j] for j in w) >= 3 for w in diffs.values())
    )

    @cache
    def feasible(x, y, n):
        if all((x | y) & e != e for e in E):
            return True
        if n == 0:
            return False
        return any(
            all(feasible(x & m, (y & m) | (x & ~m), n - 1) for m in (p, H ^ p, 0))
            for p in P
        )

    lower = max(local) + 1 if E else 0
    opt = next(i for i in range(fixed + 1) if feasible(H, 0, i))
    assert lower <= opt
    return [local, opt, fixed]


def cube(d):
    words = 1 << d
    data = Counter()
    exceptions = []
    for H in range(1, 1 << words):
        if H.bit_count() < 2:
            continue
        P = tuple(sum(((i >> j) & 1) << i for i in range(words)) & H for j in range(d))
        E = tuple(
            (1 << x) | (1 << y)
            for x, y in combinations(range(words), 2)
            if H >> x & 1 and H >> y & 1
        )
        local, a, b = depth(H, P, E)
        lb = max(local) + 1
        data[H.bit_count(), lb, a, b] += 1
        if lb < a:
            exceptions.append(H)
    return [[*k, v] for k, v in sorted(data.items())], exceptions


def edit(i, w):
    return tuple((p & ~(1 << i)) | ((w >> j & 1) << i) for j, p in enumerate(r.BITS))


def run(times, inputs):
    log = []
    for h in (26, 27, 30, 31):
        for i in (1, 3, 4):
            for w in (3, 5, 6, 7):
                menu = edit(i, w)
                for common in (False, True):
                    E = conflicts(h, common)
                    costs = []
                    for m in range(1, 8):
                        P = tuple(p for j, p in enumerate(menu) if m >> j & 1)
                        d = depth(h | 32, P, E)
                        if d is None:
                            continue
                        n = d[1]
                        a = panel(h, P, False, common, n)
                        b = panel(h, P, True, common, n)
                        assert a is not None and b is not None
                        costs.append([m, d, a, b])
                    log.append([h, i, w, common, E, costs])
    return {"cases": log, "cube": cube(3)}
