"""Charge for the offset, then permit it to choose the decoder."""

from ..thirtyeight.cohorts import bits
from .common import get


def run(times, inputs):
    old = get("cohorts")
    table = {(i, j): bits(a) + bits(b) for i, j, a, b in old["intervals"]}
    n = old["dates"]
    out = []
    for exact in [False, True]:
        cost = {
            (i, j): bits(j - i)
            + (max(table[t, t + 1] for t in range(i, j)) if exact else v)
            for (i, j), v in table.items()
        }
        fixed = {(0, 0): (0, [])}
        rows = []
        for k in range(1, n + 1):
            for j in range(k, n + 1):
                fixed[k, j] = min(
                    (max(fixed[k - 1, i][0], cost[i, j]), fixed[k - 1, i][1] + [j])
                    for i in range(k - 1, j)
                    if (k - 1, i) in fixed
                )
            c, p = fixed[k, n]
            rows.append([c + bits(k), k, p])
        if not exact:
            assert min(rows) == old["costs"][1][0]
        dp = [(0, [])]
        for j in range(1, n + 1):
            dp.append(
                min((dp[i][0] + 2 ** cost[i, j], dp[i][1] + [j]) for i in range(j))
            )
        mass, path = dp[n]
        length = bits(mass)
        lengths = [length - cost[i, j] for i, j in zip([0] + path, path)]
        # Canonical binary code in increasing length order.
        labels = []
        slot = 0
        for b, t in sorted((b, i) for i, b in enumerate(lengths)):
            labels.append([t, b, slot >> (length - b)])
            slot += 1 << (length - b)
        assert slot == mass <= 1 << length
        out.append(
            dict(fixed=min(rows), rows=rows, mass=mass, prefix=[length, path, labels])
        )
    return out
