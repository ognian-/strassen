"""Charge one for each tail producer executed while a head is live."""

from ..thirtyfour.compiler import model, transitions, c, live, obstruction
from .common import get
from functools import cache


def release(plan, cut):
    ops, full, bar, uses = model(plan, cut)
    data = ops, full, 0, uses
    start = sum(1 for b, u in uses.items() if u and not b & full)
    sizes = []
    for limit in range(1, len(ops) + 1):

        @cache
        def visit(left, load, w):
            if not left:
                return ()
            for j, d in sorted(transitions(data, left), key=lambda p: (-p[1], p[0])):
                fee = int(j > cut and bool(left & bar))
                if fee > w or load + 1 - d > 16:
                    continue
                z = visit(left ^ (1 << j), load + 1 - d, w - fee)
                if z is not None:
                    return (j, *z)

        path = visit(full, start, limit)
        count = visit.cache_info().currsize
        visit.cache_clear()
        sizes.append(count)
        if path:
            p, ren = c.replay(plan, path)
            assert live(p) <= 16
            bypass = [
                j
                for j in path
                if j > cut and ren[j] < max(ren[k] for k in ops if k <= cut)
            ]
            assert len(bypass) == limit
            return sizes, path, bypass
        if limit > 1 and sizes[-1] == sizes[-2]:
            break
    return sizes, None, []


def run(times, inputs):
    prev = get("compiler")
    assert len(prev["faces"]) == 118
    out = []
    for (tag, cut, p), (_, _, i, _) in zip(c.schedules(), prev["rows"], strict=True):
        assert obstruction(p, cut) == prev["certificates"][i]
        assert obstruction(p, 0)[0] == prev["certificates"][i][0]
        out.append([tag, i, *release(p, cut)])
    return out
