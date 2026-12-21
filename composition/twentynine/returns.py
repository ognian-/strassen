"""Simultaneous output order and exact regeneration of expired coefficients."""

from itertools import groupby

from ..twentyeight import boxes as b
from .common import old


def solve(seq, returns, trace, reverse, stored):
    pool = {end: cost for end, cost, *_ in trace}
    ids = {v: 15 - i if reverse else i for i, (t, v) in enumerate(returns)}
    for v, j in ids.items():
        assert [x * (1 if v > 0 else -1) for x in seq[abs(v) - 17]] == [
            4 * (-1) ** ((j & h).bit_count() % 2) for h in range(16)
        ]

    # Only the previous and current row are read. The pending rows
    # consume their stored portion from eviction onwards.
    def expired(end, v):
        return bool(v and abs(v) - 17 < end - 9)

    dp = {0: (0, 0, [])}
    start = 9
    for end, items in groupby(returns, key=lambda q: q[0]):
        group = [v for t, v in items]
        idle = {
            t: sum(expired(t, v) for h, v in returns if h >= end)
            for t in range(start, end + 1)
        }
        nxt = {}
        for prev, (peak, cost, log) in dp.items():
            w = max(
                [peak] + [pool[t] + stored * (idle[t] + expired(t, prev)) for t in idle]
            )
            for last in group:
                # The last choice controls every future slot. Compare
                # ascending and descending expiry order of the rest.
                for rev in (0, 1):
                    order = sorted(
                        [v for v in group if v != last],
                        key=lambda v: expired(end, v),
                        reverse=rev,
                    ) + [last]
                    top, z, live, u = w, cost, idle[end], prev
                    for v in order:
                        d = expired(end, u) + expired(end, v)
                        top = max(
                            top,
                            pool[end]
                            + stored * (live + expired(end, u))
                            + (stored < 16) * d,
                        )
                        z += d * (16 - stored)
                        live -= expired(end, v)
                        u = v
                    proposal = (top, z, log + order)
                    if last not in nxt or proposal < nxt[last]:
                        nxt[last] = proposal
        dp = nxt
        start = end + 1
    return min(dp.values())


def run(times, inputs):
    panel = b.get("boxes")
    bank = b.circuits()
    out = []
    for row, q in zip(panel["rows"], old("boxes")["rows"], strict=True):
        name, r, f, k, order, n, returns, hold, control, offsets = row
        seq, o, v, w, h = b.schedule(bank[name], r, f, k)
        assert [o, v, w, h] == [order, n, returns, hold]
        trace = b.shared(seq, w)
        assert trace == q[-1]
        bills = [solve(seq, w, trace["trace"], r, s) for s in (16, 8, 1, 0)]
        assert bills[0][0] <= trace["peak"][4]
        out.append([name, r, f, k, trace["peak"][4], bills])
    return out
