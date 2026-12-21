"""Joint return order and integer retention, priced backwards at deadlines."""

from collections import Counter
from functools import cache

from ..thirty.common import earlier
from ..twentynine.returns import b
from .common import old


def solve(returns, pool, peak):
    ts, vs = zip(*returns)

    def expired(t, x):
        return t > abs(x) - 8

    groups = [tuple(j for j, u in enumerate(ts) if u == t) for t in ts]
    # At most 16 slots per still-active user. A slack row of >=258
    # (including two scratch) never binds. Keep only finite constraints.
    times = [t for t in pool if peak - pool[t] < 258 and t <= ts[-1]]

    def add(load, v, k, t):
        return tuple(x + k * expired(g, v) for g, x in zip(times, load) if g <= t)

    def fits(load):
        return all(x <= peak - pool[t] for x, t in zip(load, times))

    def options(v, t):
        if not expired(t, v):
            return [0]
        cap = min(16, *(peak - pool[u] for u in pool if u <= t and expired(u, v)))
        return range(cap + 1)

    @cache
    def best(i, rem, v, k, load):
        # v is at position i. Its later read has already been billed.
        # All older live coefficients included here are those required by
        # this suffix. Choose the left neighbour and its lifetime now.
        t = ts[i]
        have = load[-1] if t in times else 0
        charge = (16 - k) * expired(t, v)
        scratch = int(charge > 0)
        if i == 0:
            return (
                (charge, ((v, k),)) if have + scratch <= peak - pool[t] else (9999, ())
            )
        choices = [j for j in groups[i - 1] if rem >> j & 1]
        z = (9999, ())
        tried = set()
        for j in choices:
            u = vs[j]
            # Identical expiration profiles give interchangeable labels.
            key = (
                max([t0 for t0 in pool if not expired(t0, u) and t0 <= t], default=0),
                expired(t, u),
                expired(ts[i - 1], u),
            )
            if key in tried:
                continue
            tried.add(key)
            for m in options(u, t):
                cost = (16 - m) * expired(t, u)
                if have + m + scratch + bool(cost) > peak - pool[t]:
                    continue
                q = add(load, u, m, t)
                if not fits(q):
                    continue
                new = tuple(x for g, x in zip(times, q) if g <= ts[i - 1])
                a, path = best(i - 1, rem ^ (1 << j), u, m, new)
                if a + charge + cost < z[0]:
                    z = (a + charge + cost, path + ((v, k),))
        return z

    empty = (0,) * len(times)
    ans = min(
        best(15, 65535 ^ (1 << j), vs[j], k, add(empty, vs[j], k, ts[-1]))
        for j in groups[-1]
        for k in options(vs[j], ts[-1])
        if fits(add(empty, vs[j], k, ts[-1]))
    )
    price, path = ans
    if price >= 9999:
        return None
    assert Counter(zip(ts, (v for v, k in path))) == Counter(map(tuple, returns))
    high = cost = i = 0
    for t, h in pool.items():

        def live():
            return h + sum(k for v, k in path[max(0, i - 1) :] if expired(t, v))

        high = max(high, live())
        while i < len(path) and ts[i] == t:
            fees = [16 - k for v, k in path[max(0, i - 1) : i + 1] if expired(t, v)]
            cost += sum(fees)
            high = max(high, live() + sum(map(bool, fees)))
            i += 1
    assert (i, cost) == (16, price) and high <= peak
    states = best.cache_info().currsize
    best.cache_clear()
    return [price, path, states]


def run(times, inputs):
    result = []
    for row, ref, control in zip(
        b.get("boxes")["rows"],
        earlier("boxes")["rows"],
        old("returns")["boxes"],
        strict=True,
    ):
        pool = {k: v for k, v, *_ in ref[-1]["trace"]}
        from .common import prev

        peak, _, cost, *_ = prev("returns")[len(result)]
        initial = row[6]
        assert peak == control[0] and solve(initial, pool, peak)[0] == cost
        candidates = [[peak, cost, -1, 0, cost, []]]
        deadlines = sorted({t for t, v in initial})
        for i, (t, v) in enumerate(initial):
            if t == deadlines[-1]:
                continue
            u = deadlines[deadlines.index(t) + 1]
            seq = sorted(initial[:i] + [[u, v]] + initial[i + 1 :])
            for h in range(max(pool.values()), peak + 1):
                ans = solve(seq, pool, h)
                if ans is not None:
                    candidates.append([h, 1 + ans[0], i, u, ans[0], ans[1]])
        result.append(
            [
                peak,
                cost,
                len(candidates),
                min(candidates),
                min(candidates, key=lambda v: (v[1], v[0])),
            ]
        )
    return result
