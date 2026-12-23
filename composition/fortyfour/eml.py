"""Simultaneous late reads, with closed lifetimes and an explicit colouring of intervals."""

from collections import Counter
from heapq import heappop, heappush

from ..thirtythree import eml


def allocate(intervals):
    busy = []
    available = []
    n = 0
    slots = []
    for a, b, i in sorted(intervals):
        while busy and busy[0][0] < a:
            heappush(available, heappop(busy)[1])
        if available:
            v = heappop(available)
        else:
            v = n
            n += 1
        heappush(busy, (b, v))
        slots.append((i, v))
    return n, [x for i, x in sorted(slots)]


def test(g, data):
    last = {}
    for i, (a, b) in enumerate(g.code, 1):
        if a >= 0:
            last[a] = last[b] = i
    last.update({v: len(g.code) + 1 for v in data["roots"]})
    spans = [(max(0, i - g.initial + 1), last[i], i) for i in range(len(g.linear))]
    for _, a, b, _ in g.owners:
        spans.append((a, b, len(spans)))
    assert allocate(spans)[0] == data["peak"]
    hist = Counter()
    examples = []
    for (_, start, _, old), (_, end, _, new) in zip(g.events, g.events[1:]):
        if sum(a != b for a, b in zip(old, new)) != 15 or end + 3 > len(g.code):
            continue
        first = {}
        for i in range(start + 1, end + 1):
            a, b = g.code[i - 1]
            if a >= 0:
                for v in (a, b):
                    if v in old:
                        first.setdefault(v, i)
        if len(first) < 2:
            continue
        x, y = sorted(first, key=lambda v: (first[v], v))[:2]
        n = len(spans)
        extra = [
            (first[x], end + 2, n),
            (first[y], end + 3, n + 1),
            (end + 2, end + 3, n + 2),
            (end + 3, end + 3, n + 3),
        ]
        # Copy per version. Two separate results overlap at the final use.
        peak = max(
            data["peak"],
            max(
                data["trace"][i] + sum(a <= i <= b for a, b, _ in extra)
                for i in range(first[x], end + 4)
            ),
        )
        hist[peak - data["peak"]] += 1
        if not examples:
            size, slots = allocate(spans + extra)
            assert size == peak
            examples.append([x, y, end, peak, extra, slots[-4:]])
    return [sorted(hist.items()), examples]


def run(times, inputs):
    return eml.run(times, inputs, test)
