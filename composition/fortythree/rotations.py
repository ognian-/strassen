"""Spare substitutions at both boundaries of an eight-step calendar."""

from ..thirtyeight.rotations import r


def solve(sets, tags, parents, rent=0, prices=(1, 1, 1, 1)):
    # States store the optional twelfth value and the surviving tag
    # if it has one. The eleven required tags are determined by phase.
    def step(j, state, spare):
        old, token = state
        t = (j + 1) % 4
        before = sets[j] | ({old} if old else set())
        after = sets[t] | ({spare} if spare else set())
        keep = before & after
        memo = {h[2]: h for h in tags[j]}
        if token:
            memo[old] = token

        def valid(h):
            return not h or h[2] in keep and memo.get(h[2]) == h and valid(h[0])

        memo = {x: h for x, h in memo.items() if valid(h)}
        missed = []
        for h in sorted(tags[t], key=lambda h: len(str(h))):
            a, x, y, m = h
            if y not in keep and (not x or memo.get(x) == a):
                memo[y] = h
            if memo.get(y) != h:
                assert not x or memo.get(x) == a
                missed.append(y)
                memo[y] = h
        return (spare, memo.get(spare)), len(after - before), missed

    starts = {(0, None)}
    graph = {}
    while True:
        count = len(starts)
        for start in sorted(starts, key=str):
            if start in graph:
                continue
            dp = {start: (0, [])}
            for j in range(4):
                nxt = {}
                for u, (cost, path) in dp.items():
                    for x in sorted((parents - sets[(j + 1) % 4]) | {0}):
                        v, d, z = step(j, u, x)
                        plan = (
                            cost + d * prices[j] + len(z) + rent * bool(x),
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
    k = min(wins, key=lambda i: Fraction(wins[i][0], i))
    return [len(starts), [[i, r[0]] for i, r in sorted(wins.items())], k, wins[k]]


def run(times, inputs, tariffs=None):
    from ..fortyone.common import get

    result = []
    for (j, records), f, g in zip(
        get("rotations"), r.get("rotations", r.XXIII), r.get("rotations"), strict=True
    ):
        paths, _ = r.menu(f, g)
        for ids, counts, wins in records:
            if not wins[1]:
                continue
            sets, tags = zip(*(r.keys(paths[i]) for i in ids))
            assert all(len(q) == 11 for q in sets)
            parents = {h[1] for t in tags for h in t} - {0}
            if tariffs:
                result.append(
                    [
                        j,
                        ids,
                        [
                            [
                                r,
                                p,
                                solve(sets, tags, set.union(*map(set, sets)), r, p)[:3],
                            ]
                            for r, p in tariffs
                        ],
                    ]
                )
                continue
            result.append(
                [
                    j,
                    ids,
                    solve(sets, tags, set()),
                    solve(sets, tags, parents),
                    solve(sets, tags, set.union(*map(set, sets))),
                ]
            )
    return result
