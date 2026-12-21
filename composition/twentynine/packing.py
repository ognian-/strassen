"""Exact early physical disclosure under one shared wrong reply."""

from collections import Counter
from functools import cache

from ..twentyeight import packing as p


@cache
def masks(probes, answers):
    def ok(t):
        return not t or p.meet(t, answers)

    def possible(t, m):
        if ok(t):
            return True
        if not m:
            return False
        b = m & -m
        x = probes[5 + b.bit_length()]
        return possible(t & x, m - b) and possible(t & ~x, m - b)

    return tuple(sum(1 << m for m in range(32) if possible(t, m)) for t in probes[:6])


def solve(group):
    assert group

    def cost(b):
        return min((i.bit_count() for i in range(32) if b >> i & 1), default=6)

    def meet(rows):
        out = (1 << 32) - 1
        for r in rows:
            out &= r
        return out

    joint = [meet(g) for g in group]
    bychart = list(map(meet, zip(*group, strict=True)))
    return dict(
        n=len(group),
        fixed=meet(joint),
        bychart=bychart,
        global_min=cost(meet(joint)),
        class_min=sum(map(cost, bychart)),
        price=sorted(
            Counter(
                (cost(a), sum(map(cost, g))) for a, g in zip(joint, group, strict=True)
            ).items()
        ),
        ones=[sum(not (b >> (1 << i) & 1) for b in joint) for i in range(5)],
        allowed=joint,
    )


def run(times, inputs):
    work, traces, extra, _ = p.old.prepare()
    yes = (2**32 - 1,) * 6

    def task(i, j, both, full):
        if j < 0:
            return yes
        tests, v = work[j]
        a = (
            tuple(p.old.old.first(v))
            if both and not full
            else work[i][1]
            if i >= 0
            else (1,) * 44
        )
        return masks(tests, a)

    ext = solve([task(-1, j, True, False) for i, j, h in extra])
    assert sum(not (x & 1) for x in ext["allowed"]) == 156
    samples = [
        [
            joint,
            k,
            solve(
                [
                    task(t[k & ~2], t[k], k & 2, k & 1)
                    for J, _, t in traces
                    if J == joint
                ]
            ),
        ]
        for joint in (False, True)
        for k in range(len(traces[0][2]))
    ]
    return dict(pool=ext, samples=samples)
