from ..thirtyfour.routes import p, earlier
from functools import cache


def run(times, inputs, offset=False):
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
            rows = []
            for n in p.HORIZONS:
                frames = p.old.catalog()[side, n]
                active = [j for j in range(6) if g >> j & 1]
                common = set.intersection(*(set(frames[j]["goals"]) for j in active))
                if offset:
                    best = min(
                        (
                            (
                                max(
                                    cost[j]
                                    + a[j]
                                    + n * frames[j]["rule"][y]
                                    + b[j]
                                    + n * frames[j]["rule"][z]
                                    for j in active
                                ),
                                y,
                                z,
                            )
                            for y in sorted(common)
                            for a in p.old.pareto(v)[y]
                            for z in sorted(common)
                            for b in second(y, z)
                        ),
                        default=(p.INF,),
                    )
                    rows.append(best)
                    continue
                best = min(
                    (
                        (
                            max(
                                cost[j] + a[j] + n * frames[j]["rule"][y] + b[j]
                                for j in active
                            ),
                            y,
                            route,
                            back,
                        )
                        for y in sorted(common)
                        for a, route in p.old.pareto(v)[y].items()
                        for b, back in p.old.pareto(y)[root].items()
                    ),
                    default=(p.INF,),
                )
                rows.append(best)
            return max(t[0] for t in rows), rows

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

        from .common import get
        from itertools import product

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
