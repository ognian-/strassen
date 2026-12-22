"""Charge for the offset, then permit it to choose the decoder."""

from ..thirtyeight.cohorts import bits
from ..thirtynine.common import get


def run(times, inputs):
    old = get("cohorts")
    table = {(i, j): bits(a) + bits(b) for i, j, a, b in old["intervals"]}
    n = old["dates"]
    trials = []
    for depth in range(1, 13):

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
