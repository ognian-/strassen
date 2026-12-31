"""Price simultaneous phase contracts on uninterrupted mixed-mode heads."""

from functools import cache
from itertools import product

from ..fiftyseven import pending
from ..fiftyseven.pending import liv


def maximal(collection):
    return sorted(
        m
        for m in set(collection)
        if m and not any(m != n and m & n == m for n in collection)
    )


def mix(s, t):
    return maximal({m & n for m in s for n in t})


def cover(masks):
    levels = {0: []}
    while 255 not in levels:
        stages = {m | k: r + [k] for m, r in sorted(levels.items()) for k in masks}
        assert set(stages) - levels.keys()
        levels.update(stages)
    return levels[255]


def chart_table(m, skip):
    C = pending.Chart(m, True)
    h = liv.head(m)[skip:]
    N = len(h)
    data = [h + (255,) * 4 + end for end in liv.ENDS[m]]
    width = C.widths

    @cache
    def edges(i, a, end=0):
        s = data[end]
        return [
            (i + w, b, liv.word(C.S[a][1], True, s[i : i + w], k))
            for w in width
            if i + w <= len(s)
            for k, b in enumerate(C.A[a])
        ]

    @cache
    def back(i, a, end):
        if i == len(data[end]):
            return 0
        return min(len(z) + back(j, b, end) for j, b, z in edges(i, a, end))

    @cache
    def noedit(i, a, off):
        if i >= N:
            return max(back(i, a, e) - off[e] for e in range(2))
        return min(len(z) + noedit(j, b, off) for j, b, z in edges(i, a))

    @cache
    def least(i, a, stop):
        if i >= N:
            return 0 if i == stop else 10000
        return min(len(z) + least(j, b, stop) for j, b, z in edges(i, a) if j <= stop)

    def paths(i, a, stop, cap, end=None):
        def floor(i, a):
            if end is None:
                return least(i, a, stop)
            return back(i, a, end)

        if floor(i, a) > cap:
            return
        if i == stop:
            yield ""
            return
        if end is None and i >= N:
            return
        for j, b, z in edges(i, a):
            if j <= stop and len(z) + floor(j, b) <= cap:
                for v in paths(j, b, stop, cap - len(z), end):
                    yield z + v

    def trial(s):
        opt = tuple(back(0, s, e) for e in range(2))
        R = noedit(0, s, opt)
        plan = []
        costs = [R] * 8
        for t in range(R):
            keep = {}
            for stop in range(N, N + 4):
                F = [list(paths(0, s, stop, opt[e] + t, e)) for e in range(2)]
                if not all(F):
                    continue
                common = {z[:k] for z in F[0] for k in range(len(z) + 1)} & {
                    z[:k] for z in F[1] for k in range(len(z) + 1)
                }
                bound = max(map(len, common)) + 7
                for p in paths(0, s, stop, bound):
                    w = sum(1 << r for r in range(8) if pending.locked(p, r) in common)
                    if w and w not in keep:
                        lock = max(
                            (pending.locked(p, r) for r in range(8) if w >> r & 1),
                            key=len,
                        )
                        keep[w] = [
                            stop,
                            p,
                            [next(z for z in D if z.startswith(lock)) for D in F],
                        ]
            winners = maximal(keep)
            for w in winners:
                for r in range(8):
                    if w >> r & 1:
                        costs[r] = min(costs[r], t)
            plan.append([[w, *keep[w]] for w in winners])
        menus = []
        for t in range(R + 1):
            honest = sum(1 << r for r, d in enumerate(costs) if d >= t)
            legal = [w[0] for w in plan[t]] if t < R else [255]
            menus.extend(honest & w for w in legal)
        menus = maximal(menus)
        return [s, C.S[s], opt, R, costs, menus, cover(menus), plan]

    return [trial(s) for s in range(C.n)]


def prefix(m, z):
    C = pending.Chart(m, True)
    u, v, *_ = pending.reset(C)[-1]

    def emit(initial, s):
        stages = [initial] + [{} for _ in s]
        for i in range(len(s)):
            for (a, r), p in stages[i].items():
                for w in C.widths:
                    if i + w > len(s):
                        continue
                    store = stages[i + w]
                    for k, b in enumerate(C.A[a]):
                        y = p + liv.word(C.S[a][1], True, s[i : i + w], k)
                        key = b, len(y) % 8
                        if key not in store or (len(y), y) < (
                            len(store[key]),
                            store[key],
                        ):
                            store[key] = y
        return stages[-1]

    flag = {}
    for (a, r), p in emit({(0, 0): ""}, u).items():
        key = 0 if z else a, (r + 1) % 8
        q = p + str(z)
        if key not in flag or (len(q), q) < (len(flag[key]), flag[key]):
            flag[key] = q
    return sorted((len(p), a, p) for (a, r), p in emit(flag, v).items())


def run(times, inputs):
    result = []
    all_menus = [255]
    for m in (pending.L, pending.G):
        menus = [255]
        charts = []
        for skip in range(2):
            rows = chart_table(m, skip)
            local = [255]
            for row in rows:
                local = mix(local, row[5])
            charts.append([rows, local, cover(local)])
            menus = mix(menus, local)
        all_menus = mix(all_menus, menus)
        flags = [prefix(m, z) for z in range(2)]
        joins = []
        for restart, z, n in product(range(2), range(2), range(1, 17)):
            tests = []
            for skip, (rows, *_) in enumerate(charts):
                trials = []
                for l, a, p in flags[z]:
                    j = (n - skip) // 2 + skip
                    t = l + 10 * (n + skip) - j
                    b = 0 if restart else a
                    _, _, opt, noedit, cost, *_ = rows[b]
                    r = t % 8
                    trials.append(
                        (t + max(opt) + cost[r], t + max(opt) + noedit, l, b, r, p)
                    )
                tests.append([min(trials), min(q[1] for q in trials)])
            joins.append([restart, z, n, tests])
        result.append([m, charts, menus, cover(menus), joins])
    return {"modes": result, "common": all_menus, "cover": cover(all_menus)}
