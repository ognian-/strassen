from ..thirtythree.disclosure import signals
from itertools import combinations, product
from functools import cache
from .common import get


def raw(g, code, split):
    @cache
    def solve(g, d):
        v = code(g)[0]
        if v <= 13:
            return [v]
        if d:
            for j in range(64):
                x, y = split(g, j)
                if x and y:
                    a = solve(x, d - 1)
                    if a and (b := solve(y, d - 1)):
                        return [j, a, b]

    for depth in range(1, 65):
        ans = solve(g, depth)
        if ans:
            break
    losing = []
    for j in range(64):
        x, y = split(g, j)
        q = x if not solve(x, depth - 2) else y
        assert not solve(q, depth - 2)
        losing.append([j, len(q), code(q)[0]])
    # Try a partition into four arbitrary fibres by greedily adding
    # whole arrival rows. No raw address is split.
    groups = []
    for z in sorted({r[0] for r in g}):
        rows = tuple(r for r in g if r[0] == z)
        for t in groups:
            if code(tuple(t) + rows)[0] <= 13:
                t.extend(rows)
                break
        else:
            groups.append(list(rows))
    return dict(
        depth=depth,
        tree=ans,
        rejected=losing,
        classes=[[sorted({r[0] for r in t}), code(tuple(t))] for t in groups],
    )


def faces():
    prev = get("disclosure")["faces"]
    charts = sorted(
        {x for a, b, c, z, *_ in prev for x in (a, b, z[2][0][1], z[2][1][1])}
    )
    out = []
    for a, b, c, z, *_ in prev:
        other = [x for x in charts if x not in (a, b)]
        assert z[0] == (18 if not c else 16 - c)

        @cache
        def banks(u, x):
            bits = [
                1 << i for i in range(u.bit_length()) if u >> i & 1 and not x >> i & 1
            ]
            return tuple(x | sum(q) for q in combinations(bits, min(c, len(bits))))

        for tariff in [0, 1, 2, 3]:

            def end(h):
                return (a & ~h).bit_count() + (
                    tariff * (a & ~h & 0x55555555).bit_count()
                )

            @cache
            def cold(u, path):
                if not path:
                    return end(u)
                x = path[0]
                return (x & ~u).bit_count() + min(
                    cold(h, path[1:]) for h in banks(u, x)
                )

            @cache
            def late(u, n):
                if not n:
                    return end(u)
                return max(
                    (x & ~u).bit_count() + min(late(h, n - 1) for h in banks(u, x))
                    for x in other
                )

            fees = []
            for h in banks(a, b):
                fee = (b & ~a).bit_count()
                fees.append(
                    [
                        h,
                        fee + late(h, 3),
                        [fee + cold(h, p) for p in product(other, repeat=3)],
                    ]
                )
            costs = list(zip(*(t[2] for t in fees)))
            good = [{i for i, cost in enumerate(v) if cost == min(v)} for v in costs]
            disjoint = next(
                ([i, j] for i, j in combinations(range(8), 2) if not good[i] & good[j]),
                None,
            )
            common = set.intersection(*good)
            pick = [min(good[j]) for j in (disjoint or [])]
            out.append(
                [
                    a,
                    c,
                    tariff,
                    min(t[1] for t in fees),
                    max(map(min, costs)),
                    list(map(min, costs)),
                    len(common),
                    fees[min(common)] if common else None,
                    disjoint,
                    [fees[i] for i in pick],
                    b,
                    other,
                ]
            )
    return out


def services():
    path = get("disclosure")["laws"]["path"]
    assert sum(v for _, v in path) == 6868
    changes = [i for i in range(1, len(path)) if path[i - 1][0] != path[i][0]]
    assert changes == [7, 9]
    # One optional contract replacing one directional charge, at a
    # law-independent fee. Law is fixed throughout the realized path.
    out = []
    for a, b in product([1, 2, 3, 4], repeat=2):
        for delta in range(4):
            for rate in range(1, 6):
                for i in changes:
                    base = [a, a + delta, a + 2 * delta]
                    rev = [b + delta, b, b]
                    if i == 9:
                        base, rev = rev, base
                    fixed = [x + y for x, y in zip(base, rev)]
                    other = [rate + y for y in rev]
                    late = min(max(fixed), max(other))
                    public = max(map(min, fixed, other))
                    out.append([i, base, rev, rate, fixed, other, late, public])
    return out


def run(times, inputs):
    return dict(harmonics=signals(raw), faces=faces(), incidence=services())
