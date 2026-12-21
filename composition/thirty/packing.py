"""Worst charged rereads after an accurate chart signal."""

from collections import Counter
from functools import cache

from ..twentynine.packing import p


@cache
def prices(probes, answers):
    @cache
    def goal(t):
        return not t or p.meet(t, answers)

    @cache
    def enough(a, b, k):
        if goal(a | b):
            return True
        if not k:
            return False
        for x in probes[6:]:
            if (
                (a | b) & x
                and (a | b) & ~x
                and all(enough(a & y, (b & y) | (a & ~y), k - 1) for y in (x, ~x))
            ):
                return True
        return False

    return tuple(next(h for h in range(16) if enough(t, 0, h)) for t in probes[:6])


def run(times, inputs):
    work, traces, extra, _ = p.old.prepare()
    rows = []
    for i, j, h in extra:
        tests, v = work[j]
        a = tuple(p.old.old.first(v))
        rows.append(prices(tests, a))
    return dict(rows=rows, worst=sorted(Counter(map(max, rows)).items()))
