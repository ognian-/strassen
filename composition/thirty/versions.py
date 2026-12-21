"""Reconstruct an omitted root from paid fragments of the same version."""

from concurrent.futures import ProcessPoolExecutor
from itertools import product
from multiprocessing import get_context

from ..twentyeight import comparisons as c
from .common import earlier as old


def one(job):
    overlap, n, law, script, rows = job
    flags, work, z, w, _ = c.batch(list(c.population(28023, n, 6)))
    bills = z if law == 2 else w
    active = list(range(48))
    cache = {}
    out = []
    for changes, r in zip(script, rows, strict=True):
        for x, y in changes:
            active[active.index(x)] = y
        gs, rs = c.rows(
            (
                [sum(((x >> i) & 1) << j for j, i in enumerate(active)) for x in flags],
                work,
                [bills[j] for j in active],
            )
        )
        state = c.acquire(gs, rs)
        v = state.values
        key = tuple(sorted((k, x) for k, x in v.items() if x))
        if key not in cache:
            planner = c.Planner(14)
            optimum, counts = planner.solve(state.base, v)
            assert optimum == r[-1]
            supports = {k // 16 for k, x in key}
            root = max(planner.memo, key=int.bit_count)
            # Derive the reachable subproblem graph by subset union.
            part = [0] * 16384
            for m in supports:
                part[m] = m
            for i in range(14):
                for m in range(16384):
                    if m >> i & 1:
                        part[m] |= part[m ^ 1 << i]
            assert part[-1] == root
            candidates = sorted(
                set(planner.memo) - {root}, key=lambda m: (-m.bit_count(), m)
            )
            # The root dominates all. Intersect the strict dominators of
            # every parent, including all paths to a shared descendant.
            dom = {root: {root}}
            for m in [root, *candidates]:
                for j in range(14):
                    if m >> j & 1:
                        h = part[m ^ 1 << j]
                        if h not in planner.memo:
                            continue
                        if h not in dom:
                            dom[h] = dom[m] | {h}
                        else:
                            dom[h] &= dom[m] | {h}
            gains = {m: 0 for m in candidates}
            for h, ds in dom.items():
                for m in ds - {root}:
                    gains[m] += h.bit_count()
            ranked = sorted(candidates, key=lambda m: (-gains[m], m))
            costs = []
            for number in [0, 1, 6, 48, -1]:
                saved = set(ranked[:number]) if number >= 0 else {root}
                seen = set()
                q = [root]
                while q:
                    m = q.pop()
                    if m in seen or m in saved:
                        continue
                    seen.add(m)
                    for i in range(14):
                        if m >> i & 1:
                            q.append(part[m ^ 1 << i])
                costs.append([len(seen), sum(m.bit_count() for m in seen)])
            assert costs[0] == counts[:2]
            for m, (value, order, ties) in planner.memo.items():
                assert (
                    value.bit_length() <= 63
                    and ties.bit_length() <= 64
                    and len(order) <= 14
                )
            assert costs[0][1] - costs[1][1] == max(gains.values(), default=0)
            cache[key] = [len(out), costs, [root, ranked[:48]]]
        before, costs, root = cache[key]
        assert r[3] == (before if before < len(out) else -1)
        out.append([before, costs, root])
    prices = []
    for field in [0, 1]:
        for cap in (1, 2, 3):
            for level in range(5):
                dp = {(): 0}
                for r, (k, costs, root) in zip(rows, out):
                    nxt = {}
                    for saved, bill in dp.items():
                        value = r[4][5 + field]
                        if k in saved:
                            value = min(value, costs[level][field])
                        available = set(saved) | {k}
                        for evict in (
                            available - {k} if len(available) > cap else [None]
                        ):
                            after = tuple(sorted(available - {evict}))
                            nxt[after] = min(nxt.get(after, 10**18), bill + value)
                    dp = nxt
                prices.append(
                    [field, cap, [0, 32, 192, 1536, 32][level], min(dp.values())]
                )
    return [overlap, n, law, out, prices]


def run(times, inputs):
    panel = old("comparisons")
    jobs = []
    for i, run in enumerate(panel["runs"]):
        for j, (n, law) in enumerate(product((1, 2, 4, 6), (2, 3))):
            jobs.append((i, n, law, run["script"], run["rows"][8 * j : 8 * j + 8]))
    with ProcessPoolExecutor(3, mp_context=get_context("fork")) as pool:
        return list(pool.map(one, jobs))
