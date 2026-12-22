"""One priority order, plus all dates for each verified reload."""

from ..thirtysix import links
from .common import get
from random import Random


def run(times, inputs):
    logs = []
    constraints = []
    orders = []
    rng = Random(370)
    prev = get("links")
    first = prev[0]["orders"][-1][0]
    universe = sorted(set(first + prev[1]["inherited"][0]))
    pool = [universe, first + [x for x in universe if x not in first]]
    for _ in range(50):
        g = universe[:]
        rng.shuffle(g)
        pool.append(g)

    def inspect(mode, *args):
        if mode == "priority":
            path, orient = args
            from itertools import permutations

            constraints.append(
                sorted({tuple(q[1:]) for q in orient(path, permutations)[2]})
            )
            learned = []
            results = []
            for g in pool:
                order = [x for x in g if x in path]
                if any(
                    order.index(a) < order.index(b) < order.index(c)
                    for a, b, c in learned
                ):
                    results.append(None)
                    continue
                z = orient(order)
                if z[2]:
                    learned.append(z[2][0][1:])
                results.append(z[:2])
            orders.append([path, learned, results])
            return
        paid, live, full, small, suffix = args
        rows = []
        for start, items in paid:
            group = []
            for saved, trail in items:
                path = [j for j in trail if j > 0]
                dates = []
                for d in range(len(path) + 1):
                    s = frozenset(start)
                    for i, j in enumerate(path + [None]):
                        away = saved if i < d else None
                        if len(live(s) - {away}) > 21 or j and away in full[j]:
                            break
                        if j:
                            s = s | {j}
                    else:
                        dates.append(d)
                assert trail.index(-saved) in dates
                group.append([saved, path, dates])
            # An edge changes the date by one, exchanges two adjacent
            # independent operations, or changes the stored operand alone.
            vertices = [(s, tuple(p), d) for s, p, D in group for d in D]
            todo = set(vertices)
            sizes = []
            while todo:
                seen = [todo.pop()]
                for x, p, d in seen:
                    for y, q, h in list(todo):
                        if (p == q and ((x == y and abs(d - h) == 1) or h == d)) or (
                            x == y
                            and d == h
                            and any(
                                q == p[:i] + (p[i + 1], p[i]) + p[i + 2 :]
                                for i in range(len(p) - 1)
                                if i + 1 != d
                            )
                        ):
                            seen.append((y, q, h))
                            todo.remove((y, q, h))
                sizes.append(len(seen))
            rows.append([start, group, sorted(sizes)])
        logs.append([rows, [j for j in suffix if j not in small]])

    links.run(times, inputs, inspect)
    common = [
        p for j, p in enumerate(pool) if all(r[j] == (1, 0) for _, _, r in orders)
    ]
    from functools import cache

    forbidden = set().union(*constraints)

    @cache
    def solve(s):
        if not s:
            return 1, []
        total = 0
        win = []
        for j in sorted(s):
            if any(a not in s and b == j and c in s for a, b, c in forbidden):
                continue
            n, p = solve(s - {j})
            if n:
                total += n
                if not win:
                    win = [j, *p]
        return total, win

    count, first = solve(frozenset(universe))
    if first and first not in pool:
        pool.append(first)
        logs.clear()
        orders.clear()
        constraints.clear()
        links.run(times, inputs, inspect)
        assert all(r[-1] == (1, 0) for _, _, r in orders)
        common.append(first)
    return dict(
        constraints=constraints,
        count=count,
        logs=logs,
        orders=orders,
        pool=pool,
        common=common,
    )
