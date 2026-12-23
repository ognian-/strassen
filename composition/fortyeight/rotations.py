"""Two independent optional records carried between periods."""

from itertools import combinations

from ..fortyfive.rotations import run as panels


def cycle(sets, tags, parents, rent, prices, expiry):
    wrap = len(sets)
    sets = sets * 2
    tags = tags * 2
    prices = prices * 2

    from functools import cache

    @cache
    def step(j, state, spare):
        old, token = state
        t = (j + 1) % len(sets)
        before = sets[j] | set(old)
        after = sets[t] | set(spare)
        keep = before & after
        memo = {h[2]: h for h in tags[j]}
        if token:
            memo.update(token)

        if t == wrap:
            memo.pop(expiry, None)

        def valid(h):
            return not h or h[2] in keep and memo.get(h[2]) == h and valid(h[0])

        memo = {x: h for x, h in memo.items() if valid(h)}
        missed = []
        for h in sorted(tags[t], key=lambda h: len(str(h))):
            a, x, y, _m = h
            if y not in keep and (not x or memo.get(x) == a):
                memo[y] = h
            if memo.get(y) != h:
                assert not x or memo.get(x) == a
                missed.append(y)
                memo[y] = h
        return (
            (spare, tuple((x, memo[x]) for x in spare if x in memo)),
            len(after - before),
            missed,
        )

    options = [
        [
            q
            for k in range(3)
            for q in combinations(sorted(parents - sets[(j + 1) % len(sets)]), k)
        ]
        for j in range(len(sets))
    ]
    starts = {((), ())}
    graph = {}
    while True:
        count = len(starts)
        for start in sorted(starts, key=str):
            if start in graph:
                continue
            dp = {start: (0, [])}
            for j in range(len(sets)):
                nxt = {}
                for u, (cost, path) in dp.items():
                    for x in options[j]:
                        v, d, z = step(j, u, x)
                        plan = (
                            cost + d * prices[j] + len(z) + rent * len(x),
                            path + [[x, d, z]],
                        )
                        if v not in nxt or plan < nxt[v]:
                            nxt[v] = plan
                dp = nxt
            graph[start] = dp
            starts.update(dp)
        if len(starts) == count:
            break
    # A minimum mean cycle is simple, so at most |starts| wraps.
    from fractions import Fraction

    wins = {}
    for s in sorted(starts, key=str):
        dp = {s: (0, [])}
        for k in range(1, len(starts) + 1):
            nxt = {}
            for u, (price, path) in dp.items():
                for v, (d, z) in graph[u].items():
                    row = price + d, path + z
                    if v not in nxt or row < nxt[v]:
                        nxt[v] = row
            dp = nxt
            if s in dp:
                row = [*dp[s], s]
                if k not in wins or row[0] < wins[k][0]:
                    wins[k] = row
    step.cache_clear()
    k = min(wins, key=lambda i: Fraction(wins[i][0], i))
    return [
        [expiry, len(starts)],
        [[i, r[0]] for i, r in sorted(wins.items())],
        k,
        wins[k],
    ]


def solve(sets, tags, parents, rent, prices):
    from fractions import Fraction

    options = [cycle(sets, tags, parents, rent, prices, x) for x in sorted(parents)]
    worst = max(options, key=lambda row: Fraction(row[-1][0], row[2]))
    worst[0].append([[r[0][0], r[2], r[3][0]] for r in options])
    return worst


def run(times, inputs):
    from multiprocessing import Pool

    tasks = []

    def record(*args):
        tasks.append(args)
        return [0, 0, 0]

    rows = panels(times, inputs, solver=record)
    with Pool(4) as worker:
        results = worker.starmap(solve, tasks, chunksize=1)
    return [r[:-3] + z[:3] for r, z in zip(rows, results, strict=True)]
