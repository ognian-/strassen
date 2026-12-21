"""Two marginal decisions on one physical row, one shared prefix cache."""

from collections import Counter
from functools import cache
from itertools import combinations

from ..thirty.packing import p, prices
from .common import old


def pair(probes, a, b):
    # The cache contains up to two scheduled raw answers. No extra
    # communication between the two decisions is priced or allowed.
    @cache
    def goal(i, s):
        return not s or p.meet(s, (a, b)[i])

    @cache
    def best(i, clean, spent):
        all_ = clean | spent
        if goal(i, all_):
            return (0, 0)
        return min(
            (
                (
                    1
                    + max(
                        best(i, clean & y, (spent & y) | (clean & ~y))[0]
                        for y in (x, ~x)
                    ),
                    j,
                )
                for j, x in enumerate(probes[6:], 1)
                if all_ & x and all_ & ~x
            ),
            default=(99, 0),
        )

    @cache
    def profile(i, clean, spent):
        # For a fixed true row, follow the private minimax tree. Return
        # honest length and longest length with the remaining fault budget.
        # Each actual substitution flips the bit, so the sets are disjoint.
        assert not clean & spent
        value, j = best(i, clean, spent)
        if j == 0:
            assert value == 0
            return {
                1 << k: (0, 0)
                for k in range((clean | spent).bit_length())
                if (clean | spent) >> k & 1
            }
        x = probes[5 + j]
        child = {y: profile(i, clean & y, (spent & y) | (clean & ~y)) for y in (x, ~x)}
        out = {}
        left = clean | spent
        while left:
            bit = left & -left
            left -= bit
            y = x if x & bit else ~x
            plain, worst = child[y][bit]
            if clean & bit:
                worst = max(worst, child[~y][bit][0])
            out[bit] = 1 + plain, 1 + worst
        assert max(z[1] for z in out.values()) == value
        return out

    @cache
    def actual(clean, spent):
        x, y = (profile(i, clean, spent) for i in range(2))
        assert x.keys() == y.keys()
        return max(max(x[b][0] + y[b][1], x[b][1] + y[b][0]) for b in x)

    def branch(t, bank):
        states = [(t, 0)]
        for j in bank:
            x = probes[6 + j]
            states = [
                (a & y, (b & y) | (a & ~y))
                for a, b in states
                for y in (x, ~x)
                if a | (b & y)
            ]
        rows = [[best(i, *z) for i in range(2)] for z in states]
        conservative = len(bank) + max(sum(g[0] for g in r) for r in rows)
        shared = len(bank) + max(actual(*z) for z in states)
        assert shared <= conservative
        return (conservative, bank, rows), (shared, bank)

    tables = []
    for t in probes[:6]:
        opts = []
        row = []
        for limit in (0, 1, 2):
            opts.extend(branch(t, h) for h in combinations(range(5), limit))
            row.append([min(a for a, b in opts), min(b for a, b in opts)])
        tables.append(row)
    result = [[a for a, b in row] for row in tables]
    shared = [[b for a, b in row] for row in tables]
    profile.cache_clear()
    return result, shared


def run(times, inputs):
    work, _, extra, _ = p.old.prepare()
    records = []
    joint = []
    controls = old("packing")["rows"]
    for row, (i, j, h) in enumerate(extra):
        probes, v = work[j]
        a = tuple(p.old.old.first(v))
        assert list(prices(probes, a)) == controls[row]
        b = tuple(sum(1 << z for z in range(3) if x & (73 << z)) for x in v)
        if max(controls[row]) or any(not p.meet(t, b) for t in probes[:6]):
            result, shared = pair(probes, a, b)
            joint.append([row, [max(q[0] for q in c) for c in zip(*shared)], shared])
            records.append([row, [max(q[0] for q in c) for c in zip(*result)], result])
    return dict(
        rows=records,
        joint=joint,
        joint_totals=sorted(Counter(tuple(v) for i, v, t in joint).items()),
        free=len(extra) - len(records),
        totals=sorted(Counter(tuple(v) for i, v, t in records).items()),
    )
