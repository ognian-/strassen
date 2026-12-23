from ..thirtyfour.routes import p, earlier
from functools import cache


def run(times, inputs):
    out = []
    for side in [0, 1]:
        frames = p.old.catalog()[side, 2]
        root = frames[0]["root"]

        @cache
        def finish(g, v, cost):
            rows = [p.continuation(side, n, g, v, cost)[1] for n in p.HORIZONS]
            return [max(x[0] for x in rows), rows]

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

        plans = {m: prefix(m) for m in range(1, 64)}

        def price(D):
            return max(min(G.values()) for G in D.values() if G)

        rows = []
        for m in range(1, 63, 2):
            A, B = plans[m], plans[63 ^ m]

            def best(T, g):
                return min(finish(g, root, p.UNIT)[0], min(map(price, T.values())))

            left, right = best(A, m), best(B, 63 ^ m)
            shared = []
            paid = []
            for k, D in A.items():
                E = B[k]
                deps = []
                for part in D:
                    U, V = D[part], E[part]
                    z = min(
                        (max(U.get(t, 0), V.get(t, 0)), t) for t in U.keys() | V.keys()
                    )
                    deps.append([part, *z])
                fees = []
                for fee in (0, 1, 2):
                    by = []
                    for part, bestcost, t in deps:
                        U, V = D[part], E[part]
                        if U and V:
                            split = max(min(U.values()), min(V.values())) + fee
                            by.append(
                                [min(bestcost, split), int(split < bestcost), part]
                            )
                        else:
                            by.append([bestcost, 0, part])
                    fees.append([max(r[0] for r in by), sum(r[1] for r in by), k, by])
                paid.append(fees)
                shared.append(
                    [max(price(D), price(E)), max(t[1] for t in deps), k, deps]
                )
            rows.append(
                [
                    m,
                    left,
                    right,
                    min(shared),
                    min(shared, key=lambda r: r[1]),
                    [min(t) for t in zip(*paid)],
                ]
            )
        pooled = []
        for r in rows:
            m = r[0]
            options = []
            for key, D in plans[m].items():
                E = plans[63 ^ m][key]
                # Two independent uses of one installed rule. A single
                # flag licenses separate decisions on any divergent reply.
                lock = max(
                    min(max(U.get(t, 0), V.get(t, 0)) for t in U.keys() | V.keys())
                    for part, U in D.items()
                    if U or (E[part])
                    for V in [E[part]]
                )
                split = max(price(D), price(E))
                options.append((2 * lock, 2 * split + 1, key))
            pooled.append([m, min(options), min(options, key=lambda q: q[1])])
        out.append([rows, pooled])
    return out
