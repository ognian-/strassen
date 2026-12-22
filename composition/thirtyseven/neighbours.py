"""Finish the second incoming moves with cached exact packet menus."""

from .common import get
from ..thirtythree import union
from ..thirty.union import maximal
from functools import cache, lru_cache, partial
from itertools import combinations


def check(rows, arrivals, groups, graph, domain, allowed, cover):
    @cache
    def adjacent(v):
        return set(graph[v]) | {z for z, _ in arrivals[v]}

    @lru_cache(100000)
    def choices(v, near):
        menu, need = allowed(v, near)
        return menu, need, len(cover(menu, need))

    @lru_cache(100000)
    def refine(v, w, packets):
        masks, idx, *_ = domain(v)
        wi = domain(w)[1]
        return tuple(
            maximal(
                sum(((p >> wi[m | 1 << j]) & 4095) << idx[m] for m in masks)
                for p in packets
            )
            for j in domain(v)[5][w]
        )

    @lru_cache(100000)
    def options(v, near, targets, slack):
        menu, need, minimum = choices(v, near)
        for w, packets in targets:
            for pre in refine(v, w, packets):
                menu = maximal(x & y for x in menu for y in pre)
        if not menu:
            return ()
        return tuple(
            g
            for size in range(minimum, min(len(menu), minimum + slack) + 1)
            for g in combinations(menu, size)
            if all(any(not z & ~x for x in g) for z in need)
        )

    def solve(nodes):
        todo = set(nodes)
        order = []
        while todo:
            v = next(v for v in sorted(todo) if not graph[v] & todo)
            todo.remove(v)
            order.append(v)
        near = {v: tuple(sorted(adjacent(v) & nodes)) for v in nodes}
        mins = {v: choices(v, near[v])[2] for v in nodes}
        slack = sum(len(groups[v]) - mins[v] for v in nodes) - 1

        def visit(i, left, chosen):
            if i == len(order):
                return chosen
            v = order[i]
            deps = tuple((w, chosen[w]) for w in sorted(graph[v] & nodes))
            for g in options(v, near[v], deps, left):
                hit = visit(i + 1, left - len(g) + mins[v], {v: g, **chosen})
                if hit:
                    return hit

        if slack >= 0:
            return visit(0, slack, {})

    result = []
    for j, (core, empty, _, _, cases) in rows:
        assert empty
        pairs = {tuple(sorted((x, y))) for x, n, ys in cases for y in ys}
        wins = []
        for x, y in sorted(pairs):
            val = solve(set(core) | {x, y})
            if val:
                wins.append([x, y, [[v, len(groups[v]), g] for v, g in val.items()]])
        result.append([j, len(pairs), wins])
    return result


def run(times, inputs):
    z = get("union", inputs)
    out = union.run(times, inputs, [partial(check, t) for _, _, t in z])
    return [[t["control"], t["records"]] for t in out]
