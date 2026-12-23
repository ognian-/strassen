"""Charge for the offset, then permit it to choose the decoder."""

from ..thirtyeight.cohorts import bits


def run(times, inputs):
    from ..thirtythree.delay import cohorts, held

    records = []
    pool = cohorts(8, 12, budget=4)
    for (depth, n), group in sorted(pool.items(), key=lambda z: (-len(z[1]), z[0]))[
        :16
    ]:
        frames = held(list(group), n)
        v = [
            bits(len(set(row))) + bits(max(row.count(x) for x in set(row)))
            for row in frames
        ]
        codes = solve(v)
        one = min((r[3][0], r[0], r[3][1]) for r in codes if r[3])
        from .common import get

        bound = get("minor", inputs)[-1]
        records.append(
            [
                depth,
                n,
                len(group),
                v,
                one,
                min(r[1] for r in codes),
                bound[0],
                max(bound[-1]),
            ]
        )
    return records


def solve(v):
    n = len(v)
    table = {(i, j): v[i] for i in range(n) for j in range(i + 1, n + 1)}
    trials = []
    for depth in range(1, 9):

        def width(i, j):
            # Kraft mass rounded up to impose the prefix depth limit.
            v = [table[t, t + 1] for t in range(i, j)]
            for L in range(max(v), 32):
                lengths = [min(depth, L - k) for k in v]
                if sum(1 << (depth - a) for a in lengths) <= 1 << depth:
                    return L, lengths

        costs = {(i, j): width(i, j) for i, j in table if j - i <= 2**depth}
        dp = {(0, 0): (0, [])}
        for count in range(1, n + 1):
            for j in range(count, n + 1):
                q = [
                    (
                        max(dp[count - 1, i][0], costs[i, j][0]),
                        dp[count - 1, i][1] + [j],
                    )
                    for i in range(max(count - 1, j - 2**depth), j)
                    if (count - 1, i) in dp
                ]
                if q:
                    dp[count, j] = min(q)
        best = min((v[0] + bits(k), k, v[1]) for (k, j), v in dp.items() if j == n)
        trials.append(
            [
                depth,
                best,
                [costs[i, j] for i, j in zip([0] + best[2], best[2])],
                costs.get((0, n)),
            ]
        )
    return trials
