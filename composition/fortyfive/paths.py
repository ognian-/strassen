from functools import cache

from ..thirtyfour.routes import earlier, p


def price(locked, offset="inherit"):
    out = []
    for side in [0, 1]:
        frames = p.old.catalog()[side, 2]
        root = frames[0]["root"]

        @cache
        def second(y, z):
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
        def finish(g, v, cost):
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
                return n * catalog[n][j]["rule"][y]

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
                        if locked == 2:
                            from itertools import combinations_with_replacement

                            val = min(
                                (
                                    max(min(t.get(z, p.INF) for z in pair) for t in by)
                                    + 1
                                    for pair in combinations_with_replacement(
                                        sorted(set.union(*map(set, by))), 2
                                    )
                                ),
                                default=p.INF,
                            )
                        elif locked == "variable":
                            # Short word for a specified horizon. If two winners
                            # agree, a shorter list would be available.
                            val = min(
                                max(
                                    min(t.values(), default=p.INF) + 2 - (j == h)
                                    for j, t in enumerate(by)
                                )
                                for h in range(len(by))
                            )
                        elif locked == 3:
                            assert len(by) == 3
                            val = max(min(t.values(), default=p.INF) for t in by) + 2
                        elif locked:
                            val = min(
                                (
                                    max(t[z] for t in by)
                                    for z in set.intersection(*map(set, by))
                                ),
                                default=p.INF,
                            )
                        else:
                            val = max(min(t.values(), default=p.INF) for t in by)
                        options.append(val)
                rows.append(min(options, default=p.INF))
            return (max(rows),)

        orders = [tuple(range(6)), tuple(earlier("paths")["mirror"])]

        @cache
        def follow(v, fee):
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

        def prefix(g):
            ans = []
            for (v, cut), (fee, perm, label) in follow(root, p.UNIT).items():
                D = {}
                for part in cut:
                    h = g & part
                    next_ = {}
                    if h:
                        for (u, H), (price, P, L) in follow(v, fee).items():
                            next_[u, H] = max(
                                finish(h & t, u, price)[0] for t in H if t & h
                            )
                        next_[(-1, ())] = finish(h, v, fee)[0]
                    D[part] = next_
                ans.append(((v, cut), D))
            return dict(ans)

        from itertools import product

        from ..fortythree.common import get

        ids = [m for m, x, y in get("paths")[side][1] if x[0] > y[1]]
        models = []
        for returning in (False, True):
            finish.cache_clear()
            models.append({m: prefix(m) for i in ids for m in [i, 63 ^ i]})
        for m in ids:
            candidates = []
            for key, first in models[0][m].items():

                def options(plans, part, split):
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
    return [price(t) for t in [False, True]]
