from collections import Counter
from functools import cache
from itertools import combinations


def run(times, inputs, audit=None):
    from ..piecewise_rdic_pilot import solver
    from ..twentynine.rdic import engine, reach

    rows, probes, opt = engine()
    keys = reach(rows, probes)

    def offers(k):
        for x, c, u, v, ts in probes(k):
            yield x, c, u, v, *ts

    menu, path, suffixes = solver(offers, opt, keys)

    @cache
    def coords(k, r, x, y, a):
        f, u, v = menu(k, r)[x]
        m = u if a else v
        g = menu(m, r - a)[y & m[0]][0]
        return 4**f.need + 4 ** (f.spent + g.need), 4 ** (f.spent + g.spent)

    @cache
    def check(f, g, p, q, zs):
        for (A, B), t in ((p, f), (q, g)):
            assert B == 4**t.spent and 4**t.need <= A < 4 ** (t.need + 1)
            assert ((A.bit_length() - 1) // 2 - t.spent) == t.need - t.spent
        deltas = [f.at(z) - g.at(z) for z in zs]
        assert min(deltas) == min(deltas[0], deltas[-1])
        assert max(deltas) == max(deltas[0], deltas[-1])
        assert max(map(abs, deltas)) <= max(
            abs(f.need - g.need), abs(f.spent - g.spent)
        )
        if f.need == g.need and f.spent != g.spent:
            assert (p[1] * q[0] - p[0] * q[1]) * (f.spent - g.spent) > 0
        return dict(
            route_pairs=1,
            comparisons=len(zs),
            endpoint_evaluations=min(len(zs), 2),
            profiles_equal=int(f == g),
            profile_equal_raw_distinct=int(f == g and p != q),
            profile_distinct_equal_on_Z=int(f != g and not any(deltas)),
            equal_on_Z=int(not any(deltas)),
            equal_low_only=int(deltas[0] == 0 and deltas[-1] != 0),
            equal_high_only=int(deltas[0] != 0 and deltas[-1] == 0),
            same_spend_different_entry=int(f.spent == g.spent and f.need != g.need),
        )

    limits = {}
    for (k, i), bits in keys.items():
        for r, z in enumerate(bits):
            if z:
                limits[k, r] = max(limits.get((k, r), 0), z.bit_length() - 1)

    @cache
    def high(k, r, budget):
        top = min(limits[k, r], budget)
        best = opt(k, r)[0]
        if best > top:
            return None
        for x, (f, u, v) in menu(k, r).items():
            if f.need > top:
                continue
            for a, w in enumerate((v, u)):
                z = high(w, r - a, top - f.spent) if w else 0
                if z is not None:
                    best = max(best, f.at(z))
        return best

    @cache
    def bounds(m, r, budget):
        zs = tuple(sorted(z for z in suffixes(m, r) if z <= budget))
        assert high(m, r, budget) == (zs[-1] if zs else None)
        assert not zs or zs[0] == opt(m, r)[0]
        return zs

    counts, third = Counter(), Counter()
    hole = None

    @cache
    def extend(f, g, p, q, m, r, limit):
        out = Counter()
        for h, u, v in menu(m, r).values():
            F, G = f.then(h), g.then(h)
            if max(F.need, G.need) > limit:
                continue

            def append(z):
                return z[0] + z[1] * 4**h.need, z[1] * 4**h.spent

            for a, w in enumerate((v, u)):
                z = bounds(w, r - a, limit - min(F.spent, G.spent)) if w else (0,)
                if not z:
                    continue
                if audit and w:
                    audit(menu, F, G, w, r - a, limit, z)
                out.update(check(F, G, append(p), append(q), z))
                out["different_availability"] += int(
                    any((F.at(t) <= limit) != (G.at(t) <= limit) for t in z)
                )
                out["terminal"] += int(w is None)
        return out

    for (k, i), bits in keys.items():
        for r, bs in enumerate(bits):
            if not bs:
                continue
            limit = bs.bit_length() - 1
            first = sorted(x for x, (f, _, _) in menu(k, r).items() if f.need <= limit)
            for x, y in combinations(first, 2):
                for a, b in [(0, 0), (1, 0), (0, 1), (1, 1)]:
                    if a + b > r:
                        continue
                    u = path(k, r, x, y, a, b)
                    if not u or u[0].need > limit:
                        continue
                    v = path(k, r, y, x, b, a)
                    if not v or v[0].need > limit:
                        continue
                    (f, m), (g, n) = u, v
                    assert m == n
                    z = limit - min(f.spent, g.spent)
                    zs = bounds(m, r - a - b, z)
                    if len(zs) < zs[-1] - zs[0] + 1:
                        counts["holes"] += 1
                        if hole is None:
                            hole = [m, r - a - b, z, zs]
                    p, q = coords(k, r, x, y, a), coords(k, r, y, x, b)
                    counts.update(check(f, g, p, q, zs))
                    third.update(extend(f, g, p, q, m, r - a - b, limit))
    assert counts["route_pairs"] == 234352 and counts["endpoint_evaluations"] == 412774
    return dict(two=counts, three=third, hole=hole, queries=high.cache_info().currsize)
