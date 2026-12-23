from functools import cache

from ..thirtyfour.routes import earlier, p


def price(allowed, offset="inherit", *, prices=None):
    out = []
    for side in [0, 1]:
        frames = p.old.catalog()[side, 2]
        root = frames[0]["root"]

        @cache
        def second(y, z, *, root=root):
            if offset == "inherit":
                return tuple(p.old.pareto(y)[z])
            return tuple(
                {
                    p.old.plus(a, b)
                    for a in p.old.pareto(y)[root]
                    for b in p.old.pareto(root)[z]
                }
            )

        @cache
        def finish(g, v, cost, returning, *, side=side):
            if not returning:
                return (
                    max(p.continuation(side, n, g, v, cost)[1][0] for n in p.HORIZONS),
                )
            # First horizon n is public. At most one service is allowed before seeing the second horizon.
            rows = []
            active = [j for j in range(6) if g >> j & 1]
            catalog = {n: p.old.catalog()[side, n] for n in p.HORIZONS}
            goals = {
                n: set.intersection(
                    *(set(p.old.catalog()[side, n][j]["goals"]) for j in active)
                )
                for n in p.HORIZONS
            }

            def service(n, y, j):
                return (n if prices is None else prices[n]) * catalog[n][j]["rule"][y]

            for n in p.HORIZONS:
                options = []
                for y in sorted(goals[n]):
                    for a in p.old.pareto(v)[y]:
                        by = []
                        for h in p.HORIZONS:
                            by.append(
                                {
                                    z: min(
                                        max(
                                            cost[j]
                                            + a[j]
                                            + service(n, y, j)
                                            + b[j]
                                            + service(h, z, j)
                                            for j in active
                                        )
                                        for b in second(y, z)
                                    )
                                    for z in goals[h]
                                }
                            )
                        val = min(
                            max(
                                min(t.values(), default=p.INF) + 2 - (j == h)
                                for j, t in enumerate(by)
                            )
                            for h in allowed
                        )
                        options.append(val)
                rows.append(min(options, default=p.INF))
            return (max(rows),)

        orders = [tuple(range(6)), tuple(earlier("paths")["mirror"])]

        @cache
        def follow(v, fee, *, frames=frames, orders=orders, side=side):
            options = {}
            for x, u in frames[0]["charges"]:
                if x != v:
                    continue
                for perm in orders:
                    for cut, (_, label) in p.readings(side, (v, u), perm).items():
                        price = p.old.plus(
                            p.old.plus(fee, p.UNIT), p.meter(frames, (v, u))
                        )
                        options.setdefault((u, cut), (price, perm, label))
            return options

        def prefix(g, returning, *, root=root):
            ans = []
            for (v, cut), (fee, perm, label) in follow(root, p.UNIT).items():
                D = {}
                for part in cut:
                    h = g & part
                    next_ = {}
                    if h:
                        for (u, H), (price, P, L) in follow(v, fee).items():
                            next_[u, H] = max(
                                finish(h & t, u, price, returning)[0]
                                for t in H
                                if t & h
                            )
                        next_[(-1, ())] = finish(h, v, fee, returning)[0]
                    D[part] = next_
                ans.append(((v, cut), D))
            return dict(ans)

        from itertools import product

        from ..fortythree.common import get

        ids = [m for m, x, y in get("paths")[side][1] if x[0] > y[1]]
        models = []
        for returning in (False, True):
            finish.cache_clear()
            models.append({m: prefix(m, returning) for i in ids for m in [i, 63 ^ i]})
        for m in ids:
            candidates = []
            for key, first in models[0][m].items():

                def options(plans, part, split, *, key=key, m=m):
                    a, b = [plans[t][key][part] for t in [m, 63 ^ m]]
                    if split and a and b:
                        return list(product(sorted(a), sorted(b)))
                    return [(v, v) for v in sorted(a.keys() | b.keys())]

                for split in [False, True]:
                    costs = []
                    for acts in product(*(options(models[0], z, split) for z in first)):
                        bills = [
                            max(
                                plans[t][key][part].get(act, 0)
                                for part, pair in zip(first, acts)
                                for t, act in zip([m, 63 ^ m], pair)
                            )
                            for plans in models
                        ]
                        costs.append([sum(bills) + int(split), bills, key, acts])
                    candidates.append([split, min(costs)])
            out.append(
                [
                    side,
                    m,
                    *[
                        min(t for b, t in candidates if b == split)
                        for split in [False, True]
                    ],
                ]
            )
    return out


def run(times, inputs):
    from itertools import combinations

    out = []
    for n in range(1, 4):
        for S in combinations(range(3), n):
            rows = price(S)
            out.append([S, [[i, j, a[0], b[0]] for i, j, a, b in rows]])
    return out
