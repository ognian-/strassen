"""Two absences must cover every 17-live cut in the same schedule."""

from ..thirtyfour.compiler import model, transitions, c
from ..thirtytwo.steering import spill
from functools import cache
from .common import get


def two(plan):
    data = model(plan, 0)
    ops, full, _, uses = data

    @cache
    def transitions_(left):
        live = sum(b for b, u in uses.items() if not b & left and u & (left | 1))
        return live, sorted(transitions(data, left), key=lambda t: -t[1])

    start = transitions_(full)[0]
    assert start.bit_count() == 15

    @cache
    def visit(left, absent, spent):
        if not left:
            return ()
        live, edges = transitions_(left)
        for i, d in edges:
            args = ops[i]
            keep = absent & ~args
            before = live.bit_count() - keep.bit_count()
            after = before + 1 - d
            # At any 17-live cut both absences are concurrent. Thus neither
            # can have ended before the other starts. Reloading and replacing
            # in one step would already give disjoint intervals.
            if before > 15:
                continue
            if after <= 15:
                z = visit(left ^ (1 << i), keep, spent)
                if z is not None:
                    return (i, *z)
            elif spent < 2 and keep.bit_count() == spent:
                rest = transitions_(left ^ (1 << i))[0] & ~keep
                while rest:
                    b = rest & -rest
                    rest -= b
                    z = visit(left ^ (1 << i), keep | b, spent + 1)
                    if z is not None:
                        return (i, *z)

    path = visit(full, 0, 0)
    stats = [visit.cache_info().currsize, transitions_.cache_info().currsize]
    visit.cache_clear()
    transitions_.cache_clear()
    if path:
        prog, _ = c.replay(plan, path)
        n, (_, _, first, log) = spill(prog, 15, True, (-1, -1))
        assert n == 2 and all(len(v[-1]) <= 15 for v in log)
        return stats, [path, first, log]
    return stats, None


def run(times, inputs):
    result = []
    memo = {}
    for (tag, cut, plan), ref in zip(c.schedules(), get("compiler"), strict=True):
        assert ref[-1][0] == 3
        ops, full, bar, uses = model(plan, 0)
        key = tuple(ops.values()), tuple(uses.values())
        if key not in memo:
            memo[key] = len(result), two(plan)
        ix, (stats, hit) = memo[key]
        if hit:
            c.replay(plan, hit[0])
        result.append([tag, ix, stats, hit if ix == len(result) else None])
    return result
