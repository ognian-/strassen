"""What the first restoration needs to know about the still hidden fourth loss."""

import json
from collections import Counter
from functools import cache
from itertools import combinations
from math import comb
from time import perf_counter

from ..campaign24 import ARCHIVE

BUDGETS = (0, 63)
RESETS = (0, 1, 44)


def capacity(d, r):
    return sum(comb(d, i) for i in range(min(d, r + 1) + 1))


def depths(n):
    return tuple(next(h for h in range(n) if capacity(h, r) >= n) for r in RESETS)


@cache
def basic(available):
    # available has one bit per nonempty admissible-action set.
    answers = [h for h in range(1, 8) if available >> h & 1]
    cover = min((i.bit_count(), i) for i in range(1, 8) if all(i & h for h in answers))[1]
    return cover, depths(cover.bit_count()), depths(len(answers))


def disassemble(row, eps):
    values = []
    for scores in row:
        v = min(scores)
        values.append(sum(1 << i for i, t in enumerate(scores) if t - v <= eps))
    return values


def runs(values):
    # The longest prefix with a common answer is always a safe first segment.
    meet = 7
    n = 1
    for v in values:
        if not (meet & v):
            meet = v
            n += 1
        else:
            meet &= v
    return n, 1 + sum(x != y for x, y in zip(values, values[1:]))


def summaries(values):
    hist = Counter(values)
    available = sum(1 << h for h in hist)
    cover, d, e = basic(available)
    k = len(values)
    single = (
        k - max(sum(n for h, n in hist.items() if h >> i & 1) for i in range(3)),
        k - max(hist.values()),
    )
    short, long = runs(values)
    return d, e, single, depths(short), depths(long)


def physical(keys, values, complete):
    n = len(values)
    masks = []
    for b in sorted({i for i, j in keys}):
        masks.append(sum(1 << k for k, (i, j) in enumerate(keys) if i == b))
    for bit in range(max(j for i, j in keys).bit_length()):
        masks.append(sum(1 << k for k, (i, j) in enumerate(keys) if (j >> bit) & 1))
    full = (1 << n) - 1
    if complete:
        goals = [sum(1 << k for k, v in enumerate(values) if v == t) for t in sorted(set(values))]
    else:
        goals = [sum(1 << k for k, v in enumerate(values) if v >> i & 1) for i in range(3)]

    @cache
    def done(S):
        return any(S & ~g == 0 for g in goals)

    @cache
    def choose(S):
        cuts = set()
        for m in masks:
            A = S & m
            if A and A != S:
                cuts.add(min(A, S ^ A))
        return sorted(cuts, key=lambda t: (abs(S.bit_count() - 2 * t.bit_count()), t))

    @cache
    def solve(S, r, d):
        if done(S):
            return 0, 0
        if d <= 0:
            return 10000, 0
        best = (10000, 0)
        for A in choose(S):
            for x in (A, S ^ A):
                if not r and not done(x):
                    continue
                if x.bit_count() >= best[0]:
                    continue
                b = solve(S ^ x, min(d - 1, r), d - 1)[0]
                if x.bit_count() + b > best[0]:
                    continue
                a = solve(x, min(d - 1, r - 1), d - 1)[0]
                best = min(best, (x.bit_count() + max(a, b), x))
        return best

    solutions = []
    for cap in RESETS:
        for d in range(len(masks) + 1):
            size, cut = solve(full, min(cap, d), d)
            if size < 10000:
                break
        else:
            solutions.append(None)
            continue

        def replay(S, r, h):
            value, x = solve(S, r, h)
            if done(S):
                return 0
            assert x and any(x == S & m or x == S & ~m for m in masks)
            left, right = solve(x, min(h - 1, r - 1), h - 1), solve(S ^ x, min(h - 1, r), h - 1)
            assert x.bit_count() + max(left[0], right[0]) == value
            return [x, replay(x, min(h - 1, r - 1), h - 1), replay(S ^ x, min(h - 1, r), h - 1)]

        tree = replay(full, min(cap, d), d)
        solutions.append([d, size, tree])
    # Fixed independent measurements. A fibre requires a full intersection.
    winner = None
    for d in range(len(masks) + 1):
        for ids in combinations(range(len(masks)), d):
            sets = [full]
            for i in ids:
                subsets = []
                for S in sets:
                    A = S & masks[i]
                    if A:
                        subsets.append(A)
                    if S ^ A:
                        subsets.append(S ^ A)
                sets = subsets
            if all(done(S) for S in sets):
                bill = sum(min(masks[i].bit_count(), n - masks[i].bit_count()) for i in ids)
                winner = min(winner or (d, bill, ids), (d, bill, ids))
        if winner:
            break
    assert winner and solutions[-1][0] <= winner[0]
    return dict(adaptive=solutions, fixed=winner, work=solve.cache_info().currsize)


def loss_table(triple, costs):
    x, y, z = triple
    xy, xz, yz = costs[x][y], costs[x][z], costs[y][z]
    table = []
    for j in range(len(costs)):
        if j in triple:
            continue
        a, b, c = costs[x][j], costs[y][j], costs[z][j]
        table.append((min(yz, b, c), min(xz, a, c), min(xy, a, b)))
    return table


def run(times, inputs):
    w = json.loads((ARCHIVE / "packing.json").read_text())
    assert w["control"]["errors"][0][2] == 63
    result = []
    keys = w["keys"]
    assert len(keys) == 47
    for t in w["rows"]:
        begin = perf_counter()
        costs = [[0] * len(keys) for _ in keys]
        for (i, j), v in zip(combinations(range(47), 2), t["costs"], strict=True):
            costs[i][j] = costs[j][i] = v[t["winner"]] - min(v)
        cases = []
        summary = Counter()
        bill = Counter()
        for triple, common in zip(
            combinations(range(47), 3), t["undisclosed"]["common"], strict=True
        ):
            row = loss_table(triple, costs)
            detailed = []
            for budget in BUDGETS:
                values = disassemble(row, budget)
                meet = 7
                for v in values:
                    meet &= v
                if budget == 0:
                    assert meet == common
                stats = summaries(values)
                summary[budget, *stats] += 1
                if not common:
                    remaining = [v for i, v in enumerate(keys) if i not in triple]
                    results = []
                    for full in (False, True):
                        out = physical(remaining, values, full)
                        depths = tuple(h[0] if h else -1 for h in out["adaptive"])
                        assert all(a < 0 or a >= b for a, b in zip(depths, stats[full]))
                        bill[budget, full, depths, out["fixed"][0]] += 1
                        results.append(out)
                    detailed.append(
                        dict(budget=budget, values=values, basic=stats, choices=results)
                    )
            if not common:
                cases.append([triple, detailed])
        assert len(cases) == (261 if t["joint"] else 224)
        result.append(
            dict(
                joint=t["joint"],
                answers=sorted(summary.items()),
                prices=sorted(bill.items()),
                cases=cases,
            )
        )
        times[str(t["joint"])] = perf_counter() - begin
    return dict(keys=keys, control=w["control"]["errors"][0], tables=result)
